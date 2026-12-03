"""Spec parsing for CrewKit.

A CrewKit app spec is one page of Markdown: a title, then ``##`` sections
(Problem, Users, Inputs, Outputs, Rules, ...). The planner reads the spec
through this module and nothing else — if it is not in the spec, the crew
does not know it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

# Sections the steering contract requires before any building starts.
REQUIRED_SECTIONS = ("problem", "inputs", "outputs", "rules")


@dataclass
class Spec:
    title: str
    sections: dict[str, str] = field(default_factory=dict)

    def section(self, name: str) -> str:
        """Return a section body by fuzzy (case-insensitive substring) name."""
        for key, body in self.sections.items():
            if name.lower() in key.lower():
                return body
        return ""

    def bullets(self, name: str) -> list[str]:
        """Return the ``- `` bullet lines of a section, stripped."""
        out = []
        for line in self.section(name).splitlines():
            line = line.strip()
            if line.startswith("- "):
                out.append(line[2:].strip())
        return out

    def missing_sections(self) -> list[str]:
        have = " ".join(self.sections.keys()).lower()
        return [s for s in REQUIRED_SECTIONS if s not in have]


def parse_spec(text: str) -> Spec:
    title = ""
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in text.splitlines():
        if line.startswith("# ") and not title:
            title = line[2:].strip()
        elif line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    return Spec(
        title=title or "Untitled spec",
        sections={k: "\n".join(v).strip() for k, v in sections.items()},
    )


def load_spec(path: str | Path) -> Spec:
    return parse_spec(Path(path).read_text(encoding="utf-8"))


_HEADING = re.compile(r"^##\s+", re.MULTILINE)
