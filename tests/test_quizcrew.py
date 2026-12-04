"""Tests for the QuizCrew proof app and the --simulate-tamper demo.

Run:  python -m unittest discover -s tests -v   (from the repo root)
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from crewkit.runner import run_app  # noqa: E402

SAMPLE_DOC = """# Study Notes

## Cells

**Mitochondria** — the powerhouse of the cell, where respiration happens.
**Nucleus** — the control centre that stores DNA.
Cells were first observed in 1665 by Hooke.
A typical cell is about 20 micrometres wide.

## Energy

**ATP** — the molecule that carries chemical energy in cells.
Plants convert sunlight into sugar at a rate of 6 molecules per cycle.
"""


def copy_app(tmp: Path, name: str) -> Path:
    app_dir = tmp / name
    shutil.copytree(
        REPO_ROOT / "apps" / name,
        app_dir,
        ignore=shutil.ignore_patterns("runs", "__pycache__", "sample-output"),
    )
    return app_dir


def make_doc(tmp: Path) -> Path:
    doc = tmp / "notes.md"
    doc.write_text(SAMPLE_DOC, encoding="utf-8")
    return doc


class QuizCrewRunTest(unittest.TestCase):
    def test_full_run_passes_and_quiz_is_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            app_dir = copy_app(tmp, "quizcrew")
            doc = make_doc(tmp)
            board = run_app(app_dir, doc, log=lambda *a: None)
            self.assertTrue(board.all_passed, board.tasks)
            run_dir = app_dir / "runs" / "latest"
            quiz_md = (run_dir / "QUIZ.md").read_text(encoding="utf-8")
            for section in ("## Summary card", "## Questions", "## Answer key"):
                self.assertIn(section, quiz_md)
            terms = json.loads((run_dir / "terms.json").read_text())
            self.assertEqual(
                [t["term"] for t in terms["terms"]],
                ["Mitochondria", "Nucleus", "ATP"],
            )
            self.assertEqual(
                terms["terms"][0]["definition"], "the powerhouse of the cell"
            )
            facts = json.loads((run_dir / "facts.json").read_text())
            self.assertEqual(
                [f["value"] for f in facts["facts"]], ["1665", "20", "6"]
            )
            quiz = json.loads((run_dir / "quiz.json").read_text())
            self.assertEqual(quiz["mc_count"], 3)
            self.assertEqual(quiz["sa_count"], 3)
            self.assertEqual(quiz["question_count"], 6)

    def test_run_is_deterministic(self):
        outputs = []
        for _ in range(2):
            with tempfile.TemporaryDirectory() as tmp:
                tmp = Path(tmp)
                app_dir = copy_app(tmp, "quizcrew")
                doc = make_doc(tmp)
                board = run_app(app_dir, doc, log=lambda *a: None)
                self.assertTrue(board.all_passed)
                outputs.append(
                    (app_dir / "runs" / "latest" / "QUIZ.md").read_bytes()
                )
        self.assertEqual(outputs[0], outputs[1])


class TamperTest(unittest.TestCase):
    def test_quizcrew_tamper_is_caught_by_checker(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            app_dir = copy_app(tmp, "quizcrew")
            doc = make_doc(tmp)
            board = run_app(
                app_dir, doc, log=lambda *a: None, simulate_tamper=True
            )
            self.assertFalse(board.all_passed)
            terms = board.get("terms")
            self.assertEqual(terms.status, "failed")
            self.assertIn("not grounded", terms.verdict)

    def test_reposentry_tamper_is_caught_by_checker(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            app_dir = copy_app(tmp, "reposentry")
            board = run_app(
                app_dir, REPO_ROOT, log=lambda *a: None, simulate_tamper=True
            )
            self.assertFalse(board.all_passed)
            inventory = board.get("inventory")
            self.assertEqual(inventory.status, "failed")
            self.assertIn("mismatch", inventory.verdict)

    def test_cli_tamper_exits_nonzero_with_check_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            app_dir = copy_app(tmp, "quizcrew")
            doc = make_doc(tmp)
            # A clean colour environment for the child: a leaked
            # CREWKIT_FORCE_COLOR (the demo capture exports it) must not
            # make this test depend on the caller's terminal setup.
            env = dict(os.environ, PYTHONPATH=str(REPO_ROOT))
            env.pop("CREWKIT_FORCE_COLOR", None)
            env.pop("NO_COLOR", None)
            result = subprocess.run(
                [
                    sys.executable, "-m", "crewkit", "run", str(app_dir),
                    "--target", str(doc), "--simulate-tamper",
                ],
                capture_output=True, text=True, env=env, cwd=str(REPO_ROOT),
            )
            self.assertEqual(result.returncode, 1)
            # Strip ANSI before asserting, so the assertion holds even
            # if colour codes ever do reach the captured output (on a
            # TTY, "FAIL" is painted, splitting the literal phrase).
            plain = re.sub(r"\033\[[0-9;]*m", "", result.stdout)
            self.assertIn("CHECK: FAIL", plain)
            # Piped output stays plain: no ANSI escapes.
            self.assertNotIn("\033[", result.stdout)


if __name__ == "__main__":
    unittest.main()
