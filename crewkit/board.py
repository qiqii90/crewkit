"""The shared task board.

Handover in CrewKit is by file, not by chat (see the skeleton spec): the
planner writes the task list here, the builder records its work product
here, and only the checker may move a task to ``passed``. The board is a
plain JSON file so any run can be audited and resumed.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

STATUSES = ("pending", "building", "built", "passed", "failed")


@dataclass
class Task:
    id: str
    title: str
    acceptance: str  # the checker's acceptance check, one sentence
    status: str = "pending"
    artifact: str = ""  # path of the builder's work product, if any
    verdict: str = ""  # checker's quoted reason, set on pass/fail


@dataclass
class Board:
    app: str
    spec_title: str
    tasks: list[Task] = field(default_factory=list)

    def get(self, task_id: str) -> Task:
        for task in self.tasks:
            if task.id == task_id:
                return task
        raise KeyError(task_id)

    @property
    def all_passed(self) -> bool:
        return bool(self.tasks) and all(t.status == "passed" for t in self.tasks)

    def save(self, path: str | Path) -> None:
        Path(path).write_text(
            json.dumps(asdict(self), indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    @classmethod
    def load(cls, path: str | Path) -> "Board":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        tasks = [Task(**t) for t in data.pop("tasks", [])]
        return cls(tasks=tasks, **data)
