import argparse
import json
import re
from pathlib import Path

import requests

from gaia_api import get_questions, submit_answers


def check_answers(answers, questions):
    if not isinstance(answers, list):
        raise ValueError("Answers must be a JSON list")
    expected = {q["task_id"] for q in questions}
    if not expected:
        raise ValueError("The course API returned no questions")
    ids = []
    for item in answers:
        if (not isinstance(item, dict) or not isinstance(item.get("task_id"), str)
                or not isinstance(item.get("submitted_answer"), str)):
            raise ValueError("Each answer must have a task_id and a text submitted_answer")
        if not item["submitted_answer"].strip():
            raise ValueError("An answer is blank")
        ids.append(item.get("task_id"))
    if len(ids) != len(set(ids)) or set(ids) != expected:
        raise ValueError("Answer IDs must match all course questions exactly once")


def public_space_link(username, space):
    for name in (username, space):
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}", name):
            raise ValueError("Enter a username and Space name without a URL")
    repo = f"{username}/{space}"
    response = requests.get(f"https://huggingface.co/api/spaces/{repo}", timeout=30)
    response.raise_for_status()
    info = response.json()
    if info.get("private") is not False or info.get("id", "").lower() != repo.lower():
        raise ValueError("The Space must be public and belong to your username")
    return f"https://huggingface.co/spaces/{repo}/tree/main"


def main():
    parser = argparse.ArgumentParser(description="Review and submit your own GAIA answers")
    parser.add_argument("--answers", default="answers.json")
    args = parser.parse_args()
    answers = json.loads(Path(args.answers).read_text(encoding="utf-8"))
    check_answers(answers, get_questions())
    username = input("Your Hugging Face username: ").strip()
    space = input("Your public Space name (name only): ").strip()
    link = public_space_link(username, space)
    print(f"\nCode link: {link}\nAnswers: {len(answers)}")
    unknown = sum(a["submitted_answer"].strip().lower().rstrip(".") == "unknown" for a in answers)
    print(f"Answers marked Unknown: {unknown}")
    print("Review answers.json first. This sends your answers and username to the course leaderboard API.")
    if input("Type SUBMIT to send, or press Enter to cancel: ").strip() != "SUBMIT":
        print("Cancelled. Nothing submitted.")
        return
    print(submit_answers(username, link, answers))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, requests.RequestException) as error:
        print("Submission stopped:", error)
        raise SystemExit(1)
