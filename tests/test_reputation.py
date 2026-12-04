from swarmgate.reputation import ReputationStore


def test_record_stats_flaws(tmp_path):
    store = ReputationStore(tmp_path / "rep.json")
    store.record("good", accepted=True)
    store.record("good", accepted=True)
    store.record("sloppy", accepted=False, flaw_tags=["fabricates-numbers"])
    store.record("sloppy", accepted=False, flaw_tags=["fabricates-numbers"])
    g = store.stats("good")
    assert g["first_pass_rate"] == 1.0
    s = store.stats("sloppy")
    assert s["first_pass_rate"] == 0.0 and s["flaws"]["fabricates-numbers"] == 2
    assert store.known_flaws("sloppy") == ["fabricates-numbers"]


def test_recommend_order(tmp_path):
    store = ReputationStore(tmp_path / "rep.json")
    store.record("good", accepted=True)
    store.record("bad", accepted=False)
    order = store.recommend(["bad", "new", "good"])
    assert order[0] == "good" and order[-1] == "bad" and "new" in order
