import argparse
import json
import sys
from pathlib import Path

from gaia_api import get_questions


def main():
    parser = argparse.ArgumentParser(description="Review answers without submitting")
    parser.add_argument("--answers", default="answers.json")
    args = parser.parse_args()
    answers = json.loads(Path(args.answers).read_text(encoding="utf-8"))
    questions = {item["task_id"]: item["question"] for item in get_questions()}
    for number, item in enumerate(answers, 1):
        answer = str(item.get("submitted_answer", "")).strip()
        question = questions.get(item.get("task_id"), "Task ID not found")
        flags = []
        if not answer or answer.lower().rstrip(".") == "unknown":
            flags.append("missing or unknown")
        if "\n" in answer or len(answer.split()) > 12:
            flags.append("check format")
        print(f"\n{number}. {question}\nAnswer: {answer}")
        if flags:
            print("Review:", ", ".join(flags))
    print("\nFlags are formatting hints only. This does not check correctness or submit anything.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
