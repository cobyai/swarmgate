"""Demo: the evidence chain rejects a worker that fabricates a number.

Tests check code; the evidence chain checks facts. Here a (fake) worker
summarises a pricing note but invents a discount that is not in the
input. The acceptance command passes, yet the gate rejects the attempt,
records the flaw on the worker's reputation file, and escalates after
the retry budget runs out — never silently accepting.

Run from the repository root:

    python3 examples/evidence-rejection/demo.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from swarmgate.dispatch import FakeWorker
from swarmgate.ledger import Ledger
from swarmgate.reputation import ReputationStore
from swarmgate.runner import run_task
from swarmgate.task import Task

PRICING_NOTE = "The Pro plan costs 49 USD per month. No discounts.\n"


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp) / "work"
        workdir.mkdir()
        (workdir / "pricing.md").write_text(PRICING_NOTE, encoding="utf-8")

        task = Task.from_dict({
            "id": "pricing-summary-001",
            "title": "Summarise the pricing note",
            "spec": "Summarise pricing.md. Only cite numbers from the note.",
            "inputs": ["pricing.md"],
            "acceptance_cmd": "true",  # code/tests are not the point here
            "budget": {"max_retries": 1},
        })
        # The worker hallucinates a 30% discount that the note never mentions.
        worker = FakeWorker(output="Pro is 49 USD/month, now 30% off!")

        outcome = run_task(task, worker, workdir,
                           Ledger(Path(tmp) / "receipts.jsonl"),
                           ReputationStore(Path(tmp) / "reputation.json"))
        print(json.dumps(outcome, indent=1))
        assert outcome["verdict"] == "escalated"
        assert any("30" in r for r in outcome["reasons"])
        print("\nRejected as designed: '30' is not traceable to pricing.md.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
