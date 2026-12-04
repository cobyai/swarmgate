from swarmgate.task import Task


def test_from_dict_and_prompt():
    t = Task.from_dict({
        "id": "x1", "title": "T", "spec": "do it",
        "inputs": ["a.md"], "acceptance_cmd": "true",
        "budget": {"max_retries": 1},
    })
    assert t.validate() == []
    assert t.budget.max_retries == 1
    p = t.prompt()
    assert "do it" in p and "a.md" in p and "true" in p


def test_validate_flags_missing_gate():
    t = Task.from_dict({"id": "x", "spec": "s"})
    assert any("acceptance_cmd" in p for p in t.validate())
