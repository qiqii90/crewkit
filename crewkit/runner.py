"""Crew runner: plan -> build -> check, one task at a time.

Every run writes its audit trail into ``<app_dir>/runs/latest/``:
``board.json`` (the task board), one ``<task>.json`` artifact per task,
the app's final product (if it produces one), and ``RUN-LOG.md``.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

from .agents import Builder, Checker, Planner
from .board import Board
from .output import Console
from .spec import load_spec


def _load_app_module(app_dir: Path):
    """Import the app's crew module (``<appname>.py`` next to its SPEC.md)."""
    name = app_dir.name
    module_path = app_dir / f"{name}.py"
    if not module_path.exists():
        raise FileNotFoundError(f"app module not found: {module_path}")
    spec = importlib.util.spec_from_file_location(f"crewkit_app_{name}", module_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def find_spec(app_dir: Path) -> Path:
    for candidate in ("SPEC.md", "spec.md"):
        path = app_dir / candidate
        if path.exists():
            return path
    raise FileNotFoundError(f"no SPEC.md in {app_dir}")


def run_app(
    app_dir: str | Path,
    target: str | Path,
    log=None,
    simulate_tamper: bool = False,
) -> Board:
    if log is None:
        log = Console().log
    app_dir = Path(app_dir).resolve()
    target = Path(target).resolve()
    run_dir = app_dir / "runs" / "latest"
    run_dir.mkdir(parents=True, exist_ok=True)

    spec = load_spec(find_spec(app_dir))
    module = _load_app_module(app_dir)
    task_defs = module.TASKS

    ctx = {
        "spec": spec,
        "target": target,
        "run_dir": run_dir,
        "app_dir": app_dir,
        "simulate_tamper": simulate_tamper,
    }

    planner, builder, checker = Planner(), Builder(), Checker()
    board = planner.plan(app_dir.name, spec, task_defs)
    log(f"PLAN  {spec.title}")
    for task in board.tasks:
        log(f"  - {task.id}: {task.title} | check: {task.acceptance}")

    lines = [f"# Run log — {app_dir.name}", "", f"Spec: {spec.title}", ""]
    for task_def in task_defs:
        task = board.get(task_def["id"])
        log(f"BUILD {task.id}: {task.title}")
        product = builder.execute(board, task_def, ctx)
        if (
            simulate_tamper
            and getattr(module, "TAMPER_TASK", None) == task.id
            and hasattr(module, "tamper_product")
        ):
            # Demo mode (--simulate-tamper): deliberately corrupt the
            # builder's artifact so the checker's independent
            # verification has something real to catch.
            product = module.tamper_product(product)
            Path(task.artifact).write_text(
                json.dumps(product, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            log(
                f"TAMPER demo mode: the builder's '{task.id}' output was "
                "deliberately altered — watch the checker catch it"
            )
            lines.append(
                f"- [TAMPER] **{task.id}** — demo mode altered the builder's "
                "output before the check"
            )
        ok = checker.verify(board, task_def, ctx, product)
        mark = "PASS" if ok else "FAIL"
        log(f"CHECK {task.id}: {mark} — {task.verdict}")
        lines.append(f"- [{mark}] **{task.id}** — {task.title}: {task.verdict}")
        if not ok:
            break  # one task in flight; a failed check stops the run

    if getattr(module, "FINAL_PRODUCT", None):
        final = run_dir / module.FINAL_PRODUCT
        lines += ["", f"Final product: `{module.FINAL_PRODUCT}` ({'written' if final.exists() else 'MISSING'})"]
    lines.append("")
    lines.append("Result: " + ("all tasks passed" if board.all_passed else "run stopped — see verdicts above"))
    (run_dir / "RUN-LOG.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    board.save(run_dir / "board.json")
    return board
