# swarmgate

**Dispatch work to cheap and free models. Reject anything that fails the gate. Keep the receipts.**

swarmgate is a task-dispatch gateway for AI coding and knowledge work. A strong
model (or a human) writes a *task book* — spec, input files, an acceptance
command, and a budget. swarmgate hands the grunt work to cheap or free worker
models, runs the acceptance gate, **rejects and sends back anything that fails**,
and writes a receipt for every attempt.

## Why another tool?

| Tool | What it does | What it doesn't do |
| --- | --- | --- |
| LiteLLM / Portkey | Routes API requests across models | Doesn't dispatch tasks or verify results |
| claude-code-router | Routes Claude Code traffic to cheaper models | Routes requests, not work; no acceptance |
| ccusage | Measures how much your agents cost | Only counts the bill; does no work |
| vibe-kanban | Parallel dashboard for coding agents | Human still reviews everything by eye |

swarmgate occupies the empty seat: **dispatch + verification + free-capacity
scheduling**, as one loop.

## The three signatures

1. **Evidence-chain acceptance.** Tests check code; the evidence chain checks
   *facts*. Every URL and number in a worker's output must be traceable to the
   task's input files. Untraceable = fabricated = rejected.
2. **Free-capacity scheduling.** A public registry of free tiers
   (`data/free_tiers.yaml`) tracks what free capacity exists, when it resets,
   and what expires soonest — so expiring free quota gets burned first and a
   rate-limited worker is swapped out automatically.
3. **Worker reputation files.** Every worker (model × account) accumulates a
   record: first-pass rate, rejection count, and known flaws ("embellishes
   details not in the source"). Dispatch routes by reputation, and rework
   orders automatically carry the worker's personal watch-list.

## Quick start

```bash
pip install -e .
# look at today's free capacity, soonest-expiring first
python -m swarmgate.cli quota
# run the bundled example task book against a worker CLI
python -m swarmgate.cli run examples/fizzbuzz/task.json --worker fake
# inspect the receipt ledger
python -m swarmgate.cli receipts
```

A task book is plain JSON:

```json
{
  "id": "fizzbuzz-001",
  "title": "Implement fizzbuzz(n)",
  "spec": "Write solution.py exposing fizzbuzz(n) per the classic rules.",
  "inputs": ["examples/fizzbuzz/spec.md"],
  "acceptance_cmd": "python -m pytest tests/ -q",
  "budget": {"max_retries": 2, "max_seconds": 600}
}
```

## Roadmap

- v0.1 — dispatch loop, test gate, evidence chain, JSONL ledger, reputation
  store, free-tier registry (this repo today)
- v0.2 — live free-tier probing (ask each provider what is actually left),
  automatic worker failover mid-task
- v0.3 — golden-task onboarding exam for new workers, human review queue
  containing only rejected / low-confidence items
- v0.4 — MCP surface for the ledger and reputation files

## 中文简介

swarmgate 是一个「派活网关」：强模型或人只写任务书（规格、输入文件、验收
命令、预算），粗活派给便宜甚至免费的模型干；产出先过验收门——测试不过、
或产出里的数字/链接在输入文件里找不到出处（=编造），一律拒收打回；每一
次派活、拒收、通过都留一张回执。它管三件事：派活、验真、盘活全网免费
额度。免费额度登记表在 `data/free_tiers.yaml`，欢迎提 PR 更新。

## License

MIT
