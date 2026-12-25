import base64
import tempfile
from io import BytesIO
from pathlib import Path

import requests
from openpyxl import load_workbook
from pypdf import PdfReader

from config import API_URL
from llm import ask_model

MAX_BYTES = 25 * 1024 * 1024


def download_file(task_id):
    """Download an attachment into memory, with a size limit."""
    with requests.get(f"{API_URL}/files/{task_id}", stream=True, timeout=60) as response:
        if response.status_code == 404:
            raise FileNotFoundError("The course server could not find this attachment (404)")
        response.raise_for_status()
        data = bytearray()
        for chunk in response.iter_content(65536):
            data.extend(chunk)
            if len(data) > MAX_BYTES:
                raise ValueError("Attachment exceeds the 25 MB limit")
    return bytes(data)


def read_attachment(task_id, file_name, question=""):
    """Convert supported attachments into text for the agent."""
    if not file_name:
        return ""
    data = download_file(task_id)
    extension = Path(file_name).suffix.lower()

    if extension in (".xlsx", ".xlsm"):
        workbook = load_workbook(BytesIO(data), read_only=True, data_only=True)
        lines = []
        try:
            for sheet in workbook:
                lines.append(f"Sheet: {sheet.title}")
                for row in sheet.values:
                    lines.append(str(row))
                    if len(lines) >= 2000:
                        return "\n".join(lines) + "\n[Row limit reached]"
        finally:
            workbook.close()
        return "\n".join(lines)

    if extension == ".pdf":
        reader = PdfReader(BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if extension in (".txt", ".csv", ".py", ".json", ".md"):
        # Read source files as text. Never run code from an attachment.
        return data.decode("utf-8", errors="replace")

    if extension in (".png", ".jpg", ".jpeg", ".webp"):
        image = base64.b64encode(data).decode("ascii")
        return ask_model(
            "Describe the image and transcribe visible text or labels relevant to this question:\n"
            + question, image=image,
        )

    if extension in (".mp3", ".wav", ".m4a", ".ogg", ".flac"):
        try:
            from faster_whisper import WhisperModel
        except ImportError as error:
            raise RuntimeError("Install requirements-audio.txt for audio support") from error
        with tempfile.NamedTemporaryFile(suffix=extension, delete=False) as file:
            file.write(data)
            path = Path(file.name)
        try:
            model = WhisperModel("base", device="cpu", compute_type="int8")
            segments, _ = model.transcribe(str(path))
            return " ".join(segment.text.strip() for segment in segments)
        finally:
            path.unlink(missing_ok=True)

    raise ValueError(f"Unsupported attachment type: {extension}")
