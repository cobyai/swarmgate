"""Worker adapters: how swarmgate hands a task book to a worker CLI.

A worker is any command-line agent that takes a prompt and does the work in
the current directory (CodeBuddy, aider, a local model wrapper, ...).
"""
from __future__ import annotations

import shlex
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

from .task import Task


@dataclass
class WorkerResult:
    worker: str
    output_text: str = ""
    duration_s: float = 0.0
    exit_code: int | None = 0
    usage: dict = field(default_factory=dict)   # tokens / credits, if known
    error: str = ""


class WorkerAdapter:
    name = "base"

    def run(self, task: Task, workdir: str | Path,
            extra_instructions: str = "") -> WorkerResult:
        raise NotImplementedError


class GenericCLIAdapter(WorkerAdapter):
    """Any CLI that accepts a prompt. `command` may contain {prompt}."""

    def __init__(self, name: str, command: str):
        self.name = name
        self.command = command

    def run(self, task, workdir, extra_instructions=""):
        prompt = task.prompt()
        if extra_instructions:
            prompt += "\n\n## Rework notes (previous attempt was rejected)\n" + extra_instructions
        cmd = self.command.replace("{prompt}", shlex.quote(prompt)) \
            if "{prompt}" in self.command else self.command
        start = time.time()
        try:
            proc = subprocess.run(cmd, shell=True, cwd=str(workdir),
                                  capture_output=True, text=True,
                                  timeout=task.budget.max_seconds)
            return WorkerResult(
                worker=self.name, output_text=proc.stdout,
                duration_s=round(time.time() - start, 3),
                exit_code=proc.returncode,
                error="" if proc.returncode == 0 else proc.stderr[-500:],
            )
        except subprocess.TimeoutExpired:
            return WorkerResult(worker=self.name, exit_code=None,
                                duration_s=round(time.time() - start, 3),
                                error="worker timed out")


class CodeBuddyAdapter(GenericCLIAdapter):
    """Tencent CodeBuddy CLI — its free tier (e.g. DeepSeek Flash) is a
    first-class free-capacity source in data/free_tiers.yaml."""

    def __init__(self, model: str = "deepseek-v4.1-flash",
                 binary: str = "codebuddy", account: str = ""):
        self.model = model
        label = f"codebuddy:{model}" + (f"@{account}" if account else "")
        super().__init__(label, f"{binary} -p -y --model {model} {{prompt}}")


class FakeWorker(WorkerAdapter):
    """Deterministic stand-in for tests and demos: writes canned files."""

    name = "fake"

    def __init__(self, files: dict[str, str] | None = None, output: str = "done"):
        self.files = files or {}
        self.output = output

    def run(self, task, workdir, extra_instructions=""):
        start = time.time()
        for rel, content in self.files.items():
            p = Path(workdir) / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
        return WorkerResult(worker=self.name, output_text=self.output,
                            duration_s=round(time.time() - start, 3))
