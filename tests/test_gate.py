from swarmgate.gate import judge
from swarmgate.task import Task


def _task(cmd, inputs=None):
    return Task.from_dict({"id": "g1", "spec": "s", "acceptance_cmd": cmd,
                           "inputs": inputs or []})


def test_acceptance_pass_and_fail(tmp_path):
    assert judge(_task("true"), tmp_path, "").passed
    r = judge(_task("false"), tmp_path, "")
    assert not r.passed and r.exit_code == 1


def test_evidence_blocks_fabricated_output(tmp_path):
    (tmp_path / "in.md").write_text("The report says 42 users.", encoding="utf-8")
    t = _task("true", inputs=["in.md"])
    assert judge(t, tmp_path, "Summary: 42 users.").passed
    r = judge(t, tmp_path, "Summary: 77 users.")
    assert not r.passed
    assert any("77" in reason for reason in r.reasons)
