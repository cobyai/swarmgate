"""The gate: acceptance command + evidence chain decide pass or reject."""
from __future__ import annotations

import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

from .evidence import check_output, EvidenceReport
from .task import Task


@dataclass
class GateResult:
    passed: bool
    exit_code: int | None = None
    stdout_tail: str = ""
    duration_s: float = 0.0
    evidence: EvidenceReport | None = None
    reasons: list[str] = field(default_factory=list)


def run_acceptance(task: Task, workdir: str | Path) -> GateResult:
    start = time.time()
    try:
        proc = subprocess.run(
            task.acceptance_cmd, shell=True, cwd=str(workdir),
            capture_output=True, text=True, timeout=task.budget.max_seconds,
        )
        return GateResult(
            passed=proc.returncode == 0,
            exit_code=proc.returncode,
            stdout_tail=(proc.stdout + proc.stderr)[-2000:],
            duration_s=round(time.time() - start, 3),
        )
    except subprocess.TimeoutExpired:
        return GateResult(
            passed=False, exit_code=None,
            stdout_tail="acceptance command timed out",
            duration_s=round(time.time() - start, 3),
            reasons=["acceptance command timed out"],
        )


def judge(task: Task, workdir: str | Path, output_text: str,
          check_evidence: bool = True) -> GateResult:
    """Full verdict: acceptance command must pass AND the evidence chain
    must hold for every claim in the worker's output text."""
    result = run_acceptance(task, workdir)
    reasons = list(result.reasons)
    if not result.passed:
        reasons.append(f"acceptance command exited {result.exit_code}")
    if check_evidence and task.inputs:
        corpus = []
        for rel in task.inputs:
            p = Path(workdir) / rel
            if p.exists():
                corpus.append(p.read_text(encoding="utf-8", errors="replace"))
            else:
                # A declared source that is not there means the evidence
                # chain cannot be checked at all — never silently pass
                # just because the output happened to make no claims.
                result.passed = False
                reasons.append(f"evidence: input file missing: {rel}")
        rep = check_output(output_text, corpus)
        result.evidence = rep
        reasons += rep.reasons()
        if not rep.ok:
            result.passed = False
    result.reasons = reasons
    return result
