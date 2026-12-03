"""The three roles: planner, builder, checker.

The contract (/.kiro/steering/crew-working-rules.md):

- Planner turns the spec into an ordered task list, one acceptance check
  per task. It never writes product code.
- Builder executes one task at a time and records its work product. It
  never marks its own work done.
- Checker verifies each work product against the spec and the task's
  acceptance check — by re-deriving the result independently, not by
  trusting the builder's numbers — and is the only role that can pass a
  task.

An app supplies its work as a list of task definitions::

    {
        "id": "inventory",
        "title": "Inventory the repository",
        "acceptance": "File counts match an independent `git ls-files` recount.",
        "build": fn(ctx) -> dict,                 # the work product
        "check": fn(ctx, product) -> (bool, str), # independent verification
    }

``ctx`` is a dict with at least: ``spec`` (a Spec), ``target`` (Path the
crew works on), ``run_dir`` (Path for artifacts).
"""

from __future__ import annotations

import json
from pathlib import Path

from .board import Board, Task
from .spec import Spec


class PlanError(Exception):
    """Raised when a spec or task list breaks the contract."""


class Planner:
    def plan(self, app: str, spec: Spec, task_defs: list[dict]) -> Board:
        missing = spec.missing_sections()
        if missing:
            raise PlanError(
                f"spec for {app!r} is missing required sections: "
                + ", ".join(missing)
                + " — no building before the spec is complete."
            )
        tasks = []
        for i, td in enumerate(task_defs, start=1):
            if not td.get("acceptance"):
                raise PlanError(
                    f"task {td.get('id', '?')!r} has no acceptance check; "
                    "the steering contract requires one per task."
                )
            tasks.append(
                Task(
                    id=td["id"],
                    title=td["title"],
                    acceptance=td["acceptance"],
                )
            )
            _ = i
        return Board(app=app, spec_title=spec.title, tasks=tasks)


class Builder:
    def execute(self, board: Board, task_def: dict, ctx: dict) -> dict:
        task = board.get(task_def["id"])
        task.status = "building"
        product = task_def["build"](ctx)
        run_dir = Path(ctx["run_dir"])
        run_dir.mkdir(parents=True, exist_ok=True)
        artifact = run_dir / f"{task.id}.json"
        artifact.write_text(
            json.dumps(product, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        task.artifact = str(artifact)
        task.status = "built"  # never "passed" — that is the checker's call
        return product


class Checker:
    def verify(self, board: Board, task_def: dict, ctx: dict, product: dict) -> bool:
        task = board.get(task_def["id"])
        if task.status != "built":
            task.status = "failed"
            task.verdict = f"checker refused: task status is {task.status!r}, not 'built'"
            return False
        ok, reason = task_def["check"](ctx, product)
        task.status = "passed" if ok else "failed"
        task.verdict = reason
        return ok
