"""swarmgate command line: quota / run / receipts."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .dispatch import CodeBuddyAdapter, FakeWorker, GenericCLIAdapter
from .ledger import Ledger
from .quota import burn_order, load_registry
from .reputation import ReputationStore
from .runner import run_task
from .task import Task

ROOT = Path(__file__).resolve().parent.parent
STATE = Path(".swarmgate")


def _worker(name: str):
    if name == "fake":
        return FakeWorker(files={"solution.py":
                                 "def fizzbuzz(n):\n"
                                 "    if n % 15 == 0:\n        return 'FizzBuzz'\n"
                                 "    if n % 3 == 0:\n        return 'Fizz'\n"
                                 "    if n % 5 == 0:\n        return 'Buzz'\n"
                                 "    return str(n)\n"})
    if name.startswith("codebuddy"):
        return CodeBuddyAdapter()
    if ":" in name:  # generic: "label=command..."
        label, _, cmd = name.partition("=")
        return GenericCLIAdapter(label or "cli", cmd)
    return GenericCLIAdapter(name, name + " {prompt}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="swarmgate")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("quota", help="show free capacity in burn order")
    p_run = sub.add_parser("run", help="dispatch a task book")
    p_run.add_argument("task")
    p_run.add_argument("--worker", default="codebuddy")
    p_run.add_argument("--workdir", default=None,
                       help="working directory for the worker and the gate "
                            "(default: the task book's directory, so relative "
                            "inputs and acceptance commands resolve there)")
    sub.add_parser("receipts", help="summarise the receipt ledger")
    args = ap.parse_args(argv)

    if args.cmd == "quota":
        tiers = burn_order(load_registry(ROOT / "data" / "free_tiers.yaml"))
        for t in tiers:
            print(f"{t.name:32s} {t.provider:12s} {t.quota:28s} "
                  f"resets~{t.reset_hours:g}h  verified {t.verified}")
        print("\nNote: free tiers change often — verify with the provider.")
        return 0

    STATE.mkdir(exist_ok=True)
    ledger = Ledger(STATE / "receipts.jsonl")
    if args.cmd == "receipts":
        print(json.dumps(ledger.worker_summary(), indent=1, ensure_ascii=False))
        return 0

    if args.cmd == "run":
        task = Task.load(args.task)
        rep = ReputationStore(STATE / "reputation.json")
        workdir = args.workdir or str(Path(args.task).resolve().parent)
        outcome = run_task(task, _worker(args.worker), workdir, ledger, rep)
        print(json.dumps(outcome, indent=1, ensure_ascii=False))
        return 0 if outcome["verdict"] == "accepted" else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
