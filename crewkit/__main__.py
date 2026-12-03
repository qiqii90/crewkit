"""CrewKit CLI.

Usage:
    python -m crewkit run <app_dir> --target <path>
    python -m crewkit plan <app_dir>

``run`` assembles the crew for the app spec in <app_dir> and runs it
against <target>. Exit code 0 iff every task passed its checker.
``plan`` prints the planner's task list without building anything.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .agents import Planner
from .runner import _load_app_module, find_spec, run_app
from .spec import load_spec


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="crewkit")
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="run an app's crew against a target")
    p_run.add_argument("app_dir")
    p_run.add_argument("--target", required=True, help="path the crew works on")

    p_plan = sub.add_parser("plan", help="print the plan for an app spec")
    p_plan.add_argument("app_dir")

    args = parser.parse_args(argv)

    if args.command == "plan":
        app_dir = Path(args.app_dir).resolve()
        spec = load_spec(find_spec(app_dir))
        module = _load_app_module(app_dir)
        board = Planner().plan(app_dir.name, spec, module.TASKS)
        print(f"Plan for {spec.title}")
        for task in board.tasks:
            print(f"  - {task.id}: {task.title}")
            print(f"      acceptance: {task.acceptance}")
        return 0

    board = run_app(args.app_dir, args.target)
    print("RESULT:", "all tasks passed" if board.all_passed else "FAILED — see runs/latest/RUN-LOG.md")
    return 0 if board.all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
