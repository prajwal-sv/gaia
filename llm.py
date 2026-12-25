import requests

import config


def ask_model(prompt, json_mode=False, image=None):
    """Use the Ollama server on your computer. No hosted token is needed."""
    model = config.VISION_MODEL if image else config.OLLAMA_MODEL
    if not model:
        raise ValueError("Set VISION_MODEL to an installed Ollama vision model")
    message = {"role": "user", "content": prompt}
    if image:
        message["images"] = [image]
    body = {"model": model, "messages": [message], "stream": False}
    if json_mode:
        body["format"] = "json"
    response = requests.post(f"{config.OLLAMA_URL}/api/chat", json=body, timeout=240)
    response.raise_for_status()
    return response.json()["message"]["content"].strip()
