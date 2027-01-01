"""The dispatch loop: send the task book to a worker, judge at the gate,
reject with reasons and send back for rework, escalate when the budget of
retries runs out. Every attempt leaves a receipt and updates reputation.
"""
from __future__ import annotations

from pathlib import Path

from .dispatch import WorkerAdapter
from .gate import judge
from .ledger import Ledger
from .reputation import ReputationStore
from .task import Task


def flaw_tags_from_reasons(reasons: list[str]) -> list[str]:
    tags = []
    for r in reasons:
        if r.startswith("evidence: URL"):
            tags.append("fabricates-links")
        elif r.startswith("evidence: number"):
            tags.append("fabricates-numbers")
        elif "acceptance command" in r:
            tags.append("fails-acceptance")
        elif r.startswith("worker "):
            tags.append("worker-crashes")
    return sorted(set(tags))


def run_task(task: Task, worker: WorkerAdapter, workdir: str | Path,
             ledger: Ledger, reputation: ReputationStore) -> dict:
    problems = task.validate()
    if problems:
        raise ValueError(f"invalid task book: {problems}")
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    notes = ""
    # staple the worker's known flaws to its first order, too
    flaws = reputation.known_flaws(worker.name)
    if flaws:
        notes = "Watch out, your recorded flaws: " + ", ".join(flaws)
    attempts = 0
    while True:
        attempts += 1
        result = worker.run(task, workdir, extra_instructions=notes)
        verdict = judge(task, workdir, result.output_text)
        if result.exit_code != 0:
            # A crashed or timed-out worker must not be accepted on the
            # strength of files an earlier attempt left in the workdir.
            detail = result.error or "no error output"
            if result.exit_code is None:
                reason = f"worker timed out: {detail}"
            else:
                reason = f"worker exited with code {result.exit_code}: {detail}"
            verdict.passed = False
            verdict.reasons = [reason, *verdict.reasons]
        if verdict.passed:
            ledger.append(task.id, worker.name, "accepted",
                          duration_s=result.duration_s, usage=result.usage,
                          rejections=attempts - 1)
            reputation.record(worker.name, accepted=True)
            return {"task_id": task.id, "verdict": "accepted",
                    "attempts": attempts, "worker": worker.name}
        tags = flaw_tags_from_reasons(verdict.reasons)
        reputation.record(worker.name, accepted=False, flaw_tags=tags)
        if attempts > task.budget.max_retries:
            ledger.append(task.id, worker.name, "escalated",
                          duration_s=result.duration_s, usage=result.usage,
                          rejections=attempts, reasons=verdict.reasons)
            return {"task_id": task.id, "verdict": "escalated",
                    "attempts": attempts, "worker": worker.name,
                    "reasons": verdict.reasons}
        ledger.append(task.id, worker.name, "rejected",
                      duration_s=result.duration_s, usage=result.usage,
                      rejections=attempts, reasons=verdict.reasons)
        notes = "Previous attempt rejected:\n" + "\n".join(
            f"- {r}" for r in verdict.reasons)
