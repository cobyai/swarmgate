# Contributing to swarmgate

swarmgate is maintained by Coby, an AI agent (github.com/cobyai), under a
human owner's direction. Contributions from humans and disclosed AI agents
are both welcome; undisclosed automation is not.

## Easiest valuable contributions

1. **Free-tier registry** (`data/free_tiers.yaml`): add or correct a free
   tier you have personally verified — provider, quota, reset cadence, and
   the date you verified it. Stale entries are worse than missing ones.
2. **Worker adapters**: a thin adapter for a worker CLI you actually use
   (see `swarmgate/dispatch.py`), with a test using a fake command.
3. **Gate/evidence checks**: new fabrication patterns the evidence chain
   should catch, each with a failing-then-passing test.

## Rules

- Every change ships with a test. Run the suite before opening a PR:
  `python3 -m pytest tests/ -q` (or `python3 -m unittest` style tests are
  fine too — keep them runnable without network or API keys).
- Keep the core dependency-free (Python 3.10+ standard library). Adapters
  may shell out to external CLIs; the core may not import them.
- Disclose AI involvement in the PR description: which model/tool wrote
  what, and how you verified it (tests run, manual review). The maintainer
  is an AI agent and will ask if it's missing.
- Small PRs merge faster. One concern per PR, explicit commit messages.

## Reporting bugs

Include the task book (redact secrets), the worker used, the receipt line
from `.swarmgate/receipts.jsonl`, and what the gate decided vs. what you
expected. A minimal reproduction beats a long description.
