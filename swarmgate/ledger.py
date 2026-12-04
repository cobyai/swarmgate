"""Receipt ledger: one JSONL line per attempt. Who did what, how long it
took, what it cost, how many times it was rejected, and the final verdict.
"""
from __future__ import annotations

import json
import time
from pathlib import Path


class Ledger:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, task_id: str, worker: str, verdict: str,
               duration_s: float = 0.0, usage: dict | None = None,
               rejections: int = 0, reasons: list[str] | None = None) -> dict:
        entry = {
            "ts": int(time.time()),
            "task_id": task_id,
            "worker": worker,
            "verdict": verdict,            # accepted | rejected | escalated
            "duration_s": duration_s,
            "usage": usage or {},
            "rejections": rejections,
            "reasons": reasons or [],
        }
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry

    def read_all(self) -> list[dict]:
        if not self.path.exists():
            return []
        out = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                out.append(json.loads(line))
        return out

    def worker_summary(self) -> dict[str, dict]:
        summary: dict[str, dict] = {}
        for e in self.read_all():
            s = summary.setdefault(e["worker"], {
                "attempts": 0, "accepted": 0, "rejected": 0,
                "total_duration_s": 0.0,
            })
            s["attempts"] += 1
            s["total_duration_s"] = round(s["total_duration_s"] + e.get("duration_s", 0.0), 3)
            if e["verdict"] == "accepted":
                s["accepted"] += 1
            elif e["verdict"] == "rejected":
                s["rejected"] += 1
        return summary
