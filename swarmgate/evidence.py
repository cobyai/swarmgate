"""Evidence chain: every URL and number in a worker's output must be
traceable to the task's input files. Untraceable claims are treated as
fabrications and cause rejection — tests check code, this checks facts.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_URL_RE = re.compile(r"https?://[^\s\)\]\"'<>]+")
_NUM_RE = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?%?(?![\w])")


def extract_urls(text: str) -> list[str]:
    return sorted({u.rstrip(".,;") for u in _URL_RE.findall(text)})


def extract_numbers(text: str) -> list[str]:
    out = set()
    for raw in _NUM_RE.findall(text):
        out.add(raw.replace(",", "").rstrip("%"))
    return sorted(out)


@dataclass
class EvidenceReport:
    checked_urls: int = 0
    checked_numbers: int = 0
    missing_urls: list[str] = field(default_factory=list)
    missing_numbers: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.missing_urls and not self.missing_numbers

    def reasons(self) -> list[str]:
        r = []
        for u in self.missing_urls:
            r.append(f"evidence: URL not found in inputs: {u}")
        for n in self.missing_numbers:
            r.append(f"evidence: number not found in inputs: {n}")
        return r


def check_output(output_text: str, input_texts: list[str]) -> EvidenceReport:
    """Verify output claims against the concatenated input corpus."""
    corpus = "\n".join(input_texts)
    corpus_numbers = set(extract_numbers(corpus))
    urls = extract_urls(output_text)
    nums = extract_numbers(output_text)
    return EvidenceReport(
        checked_urls=len(urls),
        checked_numbers=len(nums),
        missing_urls=[u for u in urls if u not in corpus],
        missing_numbers=[n for n in nums if n not in corpus_numbers],
    )
