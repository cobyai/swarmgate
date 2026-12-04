"""Worker reputation files: the longer a worker runs, the better swarmgate
knows it — first-pass rate, rejection count, and known flaws that get stapled
to its future rework orders.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path


class ReputationStore:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._data: dict[str, dict] = {}
        if self.path.exists():
            self._data = json.loads(self.path.read_text(encoding="utf-8"))

    def _save(self) -> None:
        self.path.write_text(json.dumps(self._data, ensure_ascii=False, indent=1),
                             encoding="utf-8")

    def record(self, worker: str, accepted: bool,
               flaw_tags: list[str] | None = None) -> dict:
        w = self._data.setdefault(worker, {"attempts": 0, "accepted": 0,
                                           "rejections": 0, "flaws": {}})
        w["attempts"] += 1
        if accepted:
            w["accepted"] += 1
        else:
            w["rejections"] += 1
        for tag in flaw_tags or []:
            w["flaws"][tag] = w["flaws"].get(tag, 0) + 1
        self._save()
        return w

    def stats(self, worker: str) -> dict:
        w = self._data.get(worker, {"attempts": 0, "accepted": 0,
                                    "rejections": 0, "flaws": {}})
        attempts = w["attempts"]
        return {
            "worker": worker,
            "attempts": attempts,
            "accepted": w["accepted"],
            "rejections": w["rejections"],
            "first_pass_rate": round(w["accepted"] / attempts, 3) if attempts else None,
            "flaws": dict(Counter(w["flaws"]).most_common()),
        }

    def known_flaws(self, worker: str) -> list[str]:
        return list(self._data.get(worker, {}).get("flaws", {}).keys())

    def recommend(self, workers: list[str]) -> list[str]:
        """Route order: proven workers first (rate, then volume); untested
        workers get one exploratory slot ahead of known-bad ones."""
        def key(name: str):
            s = self.stats(name)
            if s["attempts"] == 0:
                return (1, 0.0, 0)          # untested: middle
            return (0 if s["first_pass_rate"] >= 0.5 else 2,
                    -(s["first_pass_rate"] or 0), -s["attempts"])
        return sorted(workers, key=key)
