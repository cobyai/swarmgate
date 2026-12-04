from pathlib import Path

from swarmgate.quota import FreeTier, burn_order, load_registry

ROOT = Path(__file__).resolve().parent.parent


def test_registry_loads():
    tiers = load_registry(ROOT / "data" / "free_tiers.yaml")
    assert len(tiers) >= 4
    names = {t.name for t in tiers}
    assert any("CodeBuddy" in n for n in names)
    assert any("OpenRouter" in n for n in names)
    for t in tiers:
        assert t.verified == "2026-12-05"
        assert t.reset_hours > 0


def test_burn_order_soonest_reset_first():
    tiers = [
        FreeTier(name="monthly", reset_hours=720, priority=1),
        FreeTier(name="daily-late", reset_hours=24, priority=30),
        FreeTier(name="daily-early", reset_hours=24, priority=10),
    ]
    assert [t.name for t in burn_order(tiers)] == [
        "daily-early", "daily-late", "monthly"]
