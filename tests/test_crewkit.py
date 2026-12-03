"""Smoke tests for the CrewKit core and the RepoSentry proof app.

Run:  python -m unittest discover -s tests -v   (from the repo root)
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from crewkit.agents import Checker, PlanError, Planner  # noqa: E402
from crewkit.board import Board  # noqa: E402
from crewkit.runner import run_app  # noqa: E402
from crewkit.spec import parse_spec  # noqa: E402

SPEC_TEXT = """# Demo Spec

## Problem
A problem.

## Inputs
- stuff

## Outputs
- things

## Rules
- Be nice.
"""


def make_git_repo(path: Path) -> Path:
    def git(*args):
        subprocess.run(["git", "-C", str(path), *args], check=True,
                       capture_output=True, text=True)

    subprocess.run(["git", "init", "-q", str(path)], check=True)
    git("config", "user.email", "test@example.com")
    git("config", "user.name", "Test Author")
    (path / "app.py").write_text("# TODO: fix this later\nprint('hi')\n")
    (path / "notes.md").write_text("# Notes\nNothing here.\n")
    git("add", "-A")
    git("commit", "-q", "-m", "initial commit")
    (path / "app.py").write_text("# TODO: fix this later\n# FIXME: and this\nprint('hi')\n")
    git("add", "-A")
    git("commit", "-q", "-m", "second commit")
    return path


class SpecTest(unittest.TestCase):
    def test_parse_sections(self):
        spec = parse_spec(SPEC_TEXT)
        self.assertEqual(spec.title, "Demo Spec")
        self.assertEqual(spec.missing_sections(), [])
        self.assertEqual(spec.bullets("inputs"), ["stuff"])

    def test_planner_rejects_incomplete_spec(self):
        bad = parse_spec("# T\n\n## Problem\nonly a problem\n")
        with self.assertRaises(PlanError):
            Planner().plan("x", bad, [])

    def test_planner_rejects_task_without_acceptance(self):
        spec = parse_spec(SPEC_TEXT)
        with self.assertRaises(PlanError):
            Planner().plan("x", spec, [{"id": "t", "title": "T"}])


class BoardTest(unittest.TestCase):
    def test_roundtrip(self):
        board = Board(app="a", spec_title="S")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "board.json"
            board.save(path)
            loaded = Board.load(path)
        self.assertEqual(loaded.app, "a")
        self.assertFalse(loaded.all_passed)


class CheckerContractTest(unittest.TestCase):
    def test_checker_refuses_unbuilt_task(self):
        spec = parse_spec(SPEC_TEXT)
        board = Planner().plan(
            "x", spec,
            [{"id": "t", "title": "T", "acceptance": "it works",
              "build": lambda ctx: {}, "check": lambda ctx, p: (True, "ok")}],
        )
        ok = Checker().verify(board, {"id": "t", "check": lambda c, p: (True, "ok")}, {}, {})
        self.assertFalse(ok)
        self.assertEqual(board.get("t").status, "failed")


class RepoSentryRunTest(unittest.TestCase):
    def test_full_run_passes_on_sample_repo(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = make_git_repo(Path(tmp) / "sample")
            app_dir = Path(tmp) / "reposentry"
            # Copy the real app (spec + module) into a temp dir so the run
            # writes its audit trail there, not into the real repo.
            import shutil
            shutil.copytree(REPO_ROOT / "apps" / "reposentry", app_dir,
                            ignore=shutil.ignore_patterns("runs", "__pycache__"))
            board = run_app(app_dir, target, log=lambda *a: None)
            self.assertTrue(board.all_passed, board.tasks)
            run_dir = app_dir / "runs" / "latest"
            report = (run_dir / "REPORT.md").read_text()
            self.assertIn("## Triage notes", report)
            debt = json.loads((run_dir / "debt.json").read_text())
            self.assertEqual(debt["total_markers"], 2)  # TODO + FIXME in app.py
            activity = json.loads((run_dir / "activity.json").read_text())
            self.assertEqual(activity["total_commits"], 2)


if __name__ == "__main__":
    unittest.main()
