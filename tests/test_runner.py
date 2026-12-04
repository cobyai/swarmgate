from swarmgate.dispatch import FakeWorker
from swarmgate.ledger import Ledger
from swarmgate.reputation import ReputationStore
from swarmgate.runner import run_task
from swarmgate.task import Task


def _book(cmd, retries=1):
    return Task.from_dict({"id": "r1", "spec": "s", "acceptance_cmd": cmd,
                           "budget": {"max_retries": retries}})


def test_accept_first_try(tmp_path):
    led, rep = Ledger(tmp_path / "l.jsonl"), ReputationStore(tmp_path / "r.json")
    out = run_task(_book("true"), FakeWorker(), tmp_path / "w", led, rep)
    assert out["verdict"] == "accepted" and out["attempts"] == 1
    assert rep.stats("fake")["first_pass_rate"] == 1.0


def test_reject_then_escalate(tmp_path):
    led, rep = Ledger(tmp_path / "l.jsonl"), ReputationStore(tmp_path / "r.json")
    out = run_task(_book("false", retries=1), FakeWorker(), tmp_path / "w", led, rep)
    assert out["verdict"] == "escalated" and out["attempts"] == 2
    verdicts = [e["verdict"] for e in led.read_all()]
    assert verdicts == ["rejected", "escalated"]
    assert rep.stats("fake")["flaws"].get("fails-acceptance") == 2
