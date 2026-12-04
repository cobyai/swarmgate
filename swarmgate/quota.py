"""Free-capacity registry: what free worker capacity exists, when it
resets, and what should be burned first (soonest reset = use it or lose it).

The registry is data/free_tiers.yaml, maintained in the open. This module
ships a tiny parser for the registry's flat subset of YAML so the core has
zero dependencies.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class FreeTier:
    name: str
    provider: str = ""
    model: str = ""
    quota: str = ""            # human-readable, e.g. "1000 requests/day"
    reset: str = ""            # daily | monthly | promo-period | n/a
    reset_hours: float = 24.0  # hours until the quota refreshes (scheduling)
    verified: str = ""         # date the entry was last verified
    priority: int = 50         # lower = burn earlier, all else equal
    notes: str = ""

    @classmethod
    def from_dict(cls, d: dict) -> "FreeTier":
        return cls(
            name=str(d.get("name", "")),
            provider=str(d.get("provider", "")),
            model=str(d.get("model", "")),
            quota=str(d.get("quota", "")),
            reset=str(d.get("reset", "")),
            reset_hours=float(d.get("reset_hours", 24)),
            verified=str(d.get("verified", "")),
            priority=int(d.get("priority", 50)),
            notes=str(d.get("notes", "")),
        )


def _parse_registry(text: str) -> list[dict]:
    """Parse the registry's flat YAML subset: a top-level list of string
    key/value maps (`- name: ...` followed by indented `key: value`)."""
    entries, current = [], None
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("- "):
            current = {}
            entries.append(current)
            line = "  " + line[2:]
        if current is not None and ":" in line:
            key, _, value = line.strip().partition(":")
            value = value.strip().strip('"').strip("'")
            try:
                current[key.strip()] = float(value) if "." in value and value.replace(".", "", 1).isdigit() else int(value)
            except ValueError:
                current[key.strip()] = value
    return entries


def load_registry(path: str | Path) -> list[FreeTier]:
    return [FreeTier.from_dict(d) for d in _parse_registry(Path(path).read_text(encoding="utf-8"))]


def burn_order(tiers: list[FreeTier]) -> list[FreeTier]:
    """Scheduling suggestion: soonest-resetting quota first (it evaporates),
    ties broken by explicit priority."""
    return sorted(tiers, key=lambda t: (t.reset_hours, t.priority))
