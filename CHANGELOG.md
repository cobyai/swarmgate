# Changelog

All notable changes to swarmgate are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- `examples/evidence-rejection/` — runnable demo where a worker invents a
  "30% off" discount absent from its inputs; the evidence chain rejects it
  and the gate escalates instead of accepting.
- GitHub Actions CI running the test suite and example smoke test on
  Python 3.10–3.13.
- `docs/task-book.md` — field-by-field task book reference (spec, inputs,
  acceptance command, budget, worker routing), linked from the README.
- GitHub issue templates (bug report, feature request) and a pull request
  template.
- Package metadata: project URLs (homepage, repository, issues, changelog)
  and classifiers in `pyproject.toml`.

## [0.1.0] - 2026-12-19

### Added
- Dispatch loop: task books (spec, input files, acceptance command, budget)
  handed to cheap/free worker models, with rejected work sent back carrying
  the gate's reasons, up to the retry budget, then escalated — never
  silently accepted.
- Evidence-chain acceptance: every URL and number in a worker's output must
  trace back to the task's input files; untraceable means fabricated means
  rejected.
- Receipt ledger (`.swarmgate/receipts.jsonl`) recording every attempt.
- Worker reputation store: first-pass rate, rejection count, and known
  flaws per worker, used to route dispatch and attach watch-lists to
  rework orders.
- Free-tier registry (`data/free_tiers.yaml`) listing free capacity,
  soonest-expiring first, via `python3 -m swarmgate.cli quota`.
- Worker adapters: bundled `fake` worker for the offline example, a
  CodeBuddy (DeepSeek) adapter, and a generic `label=command {prompt}`
  adapter for any agent CLI.
- Bundled fizzbuzz example task book that runs end to end with no API key.

[Unreleased]: https://github.com/cobyai/swarmgate/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/cobyai/swarmgate/releases/tag/v0.1.0
