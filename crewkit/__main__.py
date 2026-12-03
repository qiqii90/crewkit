"""CrewKit CLI.

Usage:
    python -m crewkit run <app_dir> --target <path> [--simulate-tamper]
    python -m crewkit plan <app_dir>

``run`` assembles the crew for the app spec in <app_dir> and runs it
against <target>. Exit code 0 iff every task passed its checker.
``--simulate-tamper`` is a demo mode: the builder's output for one
task is deliberately altered so the checker's independent
verification fails (CHECK: FAIL, exit code 1) — proof the checker
really checks.
``plan`` prints the planner's task list without building anything.

All output goes through crewkit.output.Console: wrapped at 88
columns, ANSI colours on a terminal, plain text when piped.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .agents import Planner
from .output import Console
from .runner import _load_app_module, find_spec, run_app
from .spec import load_spec


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="crewkit")
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="run an app's crew against a target")
    p_run.add_argument("app_dir")
    p_run.add_argument("--target", required=True, help="path the crew works on")
    p_run.add_argument(
        "--simulate-tamper",
        action="store_true",
        help="demo mode: deliberately alter one builder output so the checker fails it",
    )

    p_plan = sub.add_parser("plan", help="print the plan for an app spec")
    p_plan.add_argument("app_dir")

    args = parser.parse_args(argv)
    console = Console()

    if args.command == "plan":
        app_dir = Path(args.app_dir).resolve()
        spec = load_spec(find_spec(app_dir))
        module = _load_app_module(app_dir)
        board = Planner().plan(app_dir.name, spec, module.TASKS)
        console.log(f"PLAN  {spec.title}")
        for task in board.tasks:
            console.log(f"  - {task.id}: {task.title}")
            console.log(f"      acceptance: {task.acceptance}")
        return 0

    board = run_app(
        args.app_dir, args.target, simulate_tamper=args.simulate_tamper
    )
    if board.all_passed:
        console.log("RESULT: all tasks passed")
        return 0
    failed = next((t for t in board.tasks if t.status == "failed"), None)
    where = f"task '{failed.id}'" if failed else "the run"
    console.log(f"CHECK: FAIL — {where} did not pass; see runs/latest/RUN-LOG.md")
    return 1


if __name__ == "__main__":
    sys.exit(main())
