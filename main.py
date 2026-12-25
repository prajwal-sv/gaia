import argparse
import json
import sys

from agent import run_agent
from file_tools import read_attachment
from gaia_api import get_questions


def solve_question(item):
    file_name = item.get("file_name") or ""
    file_text = read_attachment(item["task_id"], file_name, item["question"]) if file_name else ""
    return run_agent(item["question"], file_text)


def main():
    parser = argparse.ArgumentParser(description="Run the GAIA agent locally")
    parser.add_argument("--limit", type=int, default=1, help="Number of questions, default 1")
    parser.add_argument("--all", action="store_true", help="Run all questions")
    parser.add_argument("--task-id", help="Run one specific task")
    parser.add_argument("--output", default="answers.json")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")

    questions = get_questions()
    if args.task_id:
        questions = [item for item in questions if item["task_id"] == args.task_id]
        if not questions:
            parser.error("Task ID was not found")
    elif not args.all:
        questions = questions[:args.limit]

    answers = []
    print(f"Running {len(questions)} question(s)")
    for number, item in enumerate(questions, start=1):
        print(f"\n{number}. {item['question']}")
        try:
            answer = solve_question(item)
            answers.append({"task_id": item["task_id"], "submitted_answer": answer})
            print("Answer:", answer)
        except Exception as error:
            print("Could not solve this task:", error)
            answers.append({"task_id": item["task_id"], "submitted_answer": "Unknown"})
        # Save after each task so completed answers survive an interruption.
        with open(args.output, "w", encoding="utf-8") as file:
            json.dump(answers, file, indent=2, ensure_ascii=False)
    print(f"\nSaved {len(answers)} answer(s) to {args.output}. No submission was made.")


if __name__ == "__main__":
    # Windows terminals may otherwise fail when printing non-ASCII text.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
