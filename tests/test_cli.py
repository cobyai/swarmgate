"""CLI regression tests: the bundled example must run out of the box."""
import json
import os
from pathlib import Path

from swarmgate.cli import main

ROOT = Path(__file__).resolve().parent.parent


def test_example_task_book_accepted_from_repo_root(tmp_path, monkeypatch):
    # Regression: `run examples/fizzbuzz/task.json --worker fake` used to
    # escalate because the workdir defaulted to the caller's cwd, where the
    # example's relative inputs/acceptance command do not resolve, and the
    # acceptance command required pytest.
    monkeypatch.chdir(tmp_path)
    task = ROOT / "examples" / "fizzbuzz" / "task.json"
    solution = task.parent / "solution.py"
    try:
        assert main(["run", str(task), "--worker", "fake"]) == 0
        receipts = (tmp_path / ".swarmgate" / "receipts.jsonl").read_text()
        last = json.loads(receipts.strip().splitlines()[-1])
        assert last["task_id"] == "fizzbuzz-001"
        assert last["verdict"] == "accepted"
    finally:
        if solution.exists():
            os.remove(solution)
