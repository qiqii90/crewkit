"""Terminal output for the CrewKit CLI.

One place decides how a run looks. Lines wrap at ``WIDTH`` columns so
nothing runs off the right edge of an 80–90 column terminal, and the
PLAN / BUILD / CHECK labels and PASS / FAIL verdicts are coloured with
ANSI escapes when the output is a real terminal (or
``CREWKIT_FORCE_COLOR`` is set, which the demo capture uses). Piped
output stays plain text — the same words, no escapes — so logs stay
parseable and tests are unaffected. ``NO_COLOR`` always wins.
"""

from __future__ import annotations

import os
import re
import sys
import textwrap

WIDTH = 88

_GREEN = "\033[32m"
_RED = "\033[31m"
_CYAN = "\033[36m"
_YELLOW = "\033[33m"
_BOLD = "\033[1m"
_RESET = "\033[0m"

_LABEL_COLORS = {
    "PLAN": _CYAN,
    "BUILD": _YELLOW,
    "CHECK": _CYAN,
    "TAMPER": _RED,
}


class Console:
    def __init__(self, stream=None, width: int = WIDTH):
        self.stream = stream if stream is not None else sys.stdout
        self.width = width
        if os.environ.get("NO_COLOR"):
            self.color = False
        elif os.environ.get("CREWKIT_FORCE_COLOR"):
            self.color = True
        else:
            isatty = getattr(self.stream, "isatty", None)
            self.color = bool(isatty and isatty())

    def _paint(self, line: str) -> str:
        if not self.color:
            return line
        m = re.match(r"^(PLAN|BUILD|CHECK|TAMPER)\b", line)
        if m:
            label = m.group(1)
            line = (
                _LABEL_COLORS[label] + _BOLD + label + _RESET + line[m.end():]
            )
        line = re.sub(r"\bPASS\b", _GREEN + _BOLD + "PASS" + _RESET, line)
        line = re.sub(r"\bFAIL\b", _RED + _BOLD + "FAIL" + _RESET, line)
        return line

    def log(self, message: str = "") -> None:
        for raw in str(message).splitlines() or [""]:
            indent = len(raw) - len(raw.lstrip())
            prefix = " " * indent
            chunks = textwrap.wrap(
                raw.strip(),
                width=max(20, self.width - indent - 2),
                break_long_words=False,
                break_on_hyphens=False,
            ) or [""]
            for i, chunk in enumerate(chunks):
                pad = prefix if i == 0 else prefix + "  "
                print(self._paint(pad + chunk), file=self.stream)
