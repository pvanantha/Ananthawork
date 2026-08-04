#!/usr/bin/env python3
"""A simple command-line to-do list app with JSON persistence."""

import argparse
import json
import sys
from pathlib import Path

DEFAULT_FILE = Path.home() / ".todo.json"


def load_tasks(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_tasks(path: Path, tasks: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)


def add_task(tasks: list[dict], description: str) -> dict:
    next_id = max((t["id"] for t in tasks), default=0) + 1
    task = {"id": next_id, "description": description, "done": False}
    tasks.append(task)
    return task


def find_task(tasks: list[dict], task_id: int) -> dict | None:
    return next((t for t in tasks if t["id"] == task_id), None)


def mark_done(tasks: list[dict], task_id: int) -> bool:
    task = find_task(tasks, task_id)
    if task is None:
        return False
    task["done"] = True
    return True


def remove_task(tasks: list[dict], task_id: int) -> bool:
    task = find_task(tasks, task_id)
    if task is None:
        return False
    tasks.remove(task)
    return True


def format_task(task: dict) -> str:
    status = "x" if task["done"] else " "
    return f"[{status}] {task['id']}: {task['description']}"


def print_tasks(tasks: list[dict]) -> None:
    if not tasks:
        print("No tasks yet.")
        return
    for task in tasks:
        print(format_task(task))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="A simple command-line to-do list app.")
    parser.add_argument(
        "-f", "--file", type=Path, default=DEFAULT_FILE,
        help=f"path to the JSON file used for storage (default: {DEFAULT_FILE})",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="add a new task")
    add_parser.add_argument("description", help="description of the task")

    subparsers.add_parser("list", help="list all tasks")

    done_parser = subparsers.add_parser("done", help="mark a task as done")
    done_parser.add_argument("id", type=int, help="id of the task to mark done")

    remove_parser = subparsers.add_parser("remove", help="remove a task")
    remove_parser.add_argument("id", type=int, help="id of the task to remove")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    tasks = load_tasks(args.file)

    if args.command == "add":
        task = add_task(tasks, args.description)
        save_tasks(args.file, tasks)
        print(f"Added task {task['id']}: {task['description']}")
    elif args.command == "list":
        print_tasks(tasks)
    elif args.command == "done":
        if mark_done(tasks, args.id):
            save_tasks(args.file, tasks)
            print(f"Marked task {args.id} as done.")
        else:
            print(f"No task with id {args.id}.", file=sys.stderr)
            return 1
    elif args.command == "remove":
        if remove_task(tasks, args.id):
            save_tasks(args.file, tasks)
            print(f"Removed task {args.id}.")
        else:
            print(f"No task with id {args.id}.", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
