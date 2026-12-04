"""Task books: the unit of work swarmgate dispatches.

A task book is a plain JSON document with a spec, the input files the worker
may rely on, an acceptance command that decides pass/fail, and a budget.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path


@dataclass
class Budget:
    max_retries: int = 2          # rework attempts after the first rejection
    max_seconds: int = 900        # wall-clock budget for one attempt
    max_cost_usd: float = 0.0     # 0 = free workers only

    @classmethod
    def from_dict(cls, d: dict | None) -> "Budget":
        d = d or {}
        return cls(
            max_retries=int(d.get("max_retries", 2)),
            max_seconds=int(d.get("max_seconds", 900)),
            max_cost_usd=float(d.get("max_cost_usd", 0.0)),
        )


@dataclass
class Task:
    id: str
    title: str
    spec: str
    inputs: list[str] = field(default_factory=list)   # files the output may cite
    acceptance_cmd: str = ""                          # shell cmd; exit 0 = pass
    budget: Budget = field(default_factory=Budget)
    worker_hint: str = ""                             # preferred worker name

    def validate(self) -> list[str]:
        problems = []
        if not self.id:
            problems.append("task id is empty")
        if not self.spec:
            problems.append("spec is empty")
        if not self.acceptance_cmd:
            problems.append("acceptance_cmd is empty (the gate needs a command)")
        if self.budget.max_retries < 0:
            problems.append("max_retries must be >= 0")
        return problems

    @classmethod
    def from_dict(cls, d: dict) -> "Task":
        return cls(
            id=str(d.get("id", "")),
            title=str(d.get("title", "")),
            spec=str(d.get("spec", "")),
            inputs=[str(x) for x in d.get("inputs", [])],
            acceptance_cmd=str(d.get("acceptance_cmd", "")),
            budget=Budget.from_dict(d.get("budget")),
            worker_hint=str(d.get("worker_hint", "")),
        )

    @classmethod
    def load(cls, path: str | Path) -> "Task":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    def to_dict(self) -> dict:
        return asdict(self)

    def prompt(self) -> str:
        """Render the task book as a worker prompt."""
        lines = [f"# Task: {self.title or self.id}", "", self.spec]
        if self.inputs:
            lines += ["", "Input files (your only sources — do not invent "
                          "facts, numbers or links beyond them):"]
            lines += [f"- {p}" for p in self.inputs]
        lines += ["", f"Acceptance: `{self.acceptance_cmd}` must exit 0."]
        return "\n".join(lines)
