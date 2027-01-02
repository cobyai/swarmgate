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


def test_missing_input_file_fails_gate(tmp_path):
    # Declared source absent: evidence chain is unverifiable, so the gate
    # must reject even when the output makes no numeric/URL claims.
    t = _task("true", inputs=["missing.md"])
    r = judge(t, tmp_path, "done, no claims")
    assert not r.passed
    assert any("missing.md" in reason for reason in r.reasons)
