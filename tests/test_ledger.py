from swarmgate.ledger import Ledger


def test_append_and_summary(tmp_path):
    led = Ledger(tmp_path / "r.jsonl")
    led.append("t1", "w1", "rejected", duration_s=1.5, rejections=1)
    led.append("t1", "w1", "accepted", duration_s=2.0, rejections=1)
    led.append("t2", "w2", "accepted", duration_s=0.5)
    entries = led.read_all()
    assert len(entries) == 3 and entries[0]["verdict"] == "rejected"
    s = led.worker_summary()
    assert s["w1"]["attempts"] == 2 and s["w1"]["accepted"] == 1
    assert s["w1"]["total_duration_s"] == 3.5
