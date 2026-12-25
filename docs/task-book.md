# Task book reference

A task book is the unit of work swarmgate dispatches: one JSON file that a
strong model (or a human) writes, a cheap/free worker executes, and the gate
verifies. This page documents every field, exactly as `swarmgate/task.py`
parses it today.

```json
{
  "id": "fizzbuzz-001",
  "title": "Implement fizzbuzz(n)",
  "spec": "Write solution.py exposing fizzbuzz(n) per the classic rules.",
  "inputs": ["spec.md"],
  "acceptance_cmd": "python3 -m unittest discover -s tests -t . -v",
  "budget": { "max_retries": 2, "max_seconds": 900, "max_cost_usd": 0.0 },
  "worker_hint": ""
}
```

## Fields

| Field | Type | Required | Default | Meaning |
| --- | --- | --- | --- | --- |
| `id` | string | yes | `""` | Stable task identifier. Appears on every receipt, so keep it unique per task. Validation fails when empty. |
| `title` | string | no | `""` | Human-readable title. Used as the prompt heading; falls back to `id`. |
| `spec` | string | yes | `""` | The work order itself, rendered verbatim into the worker prompt. Validation fails when empty. |
| `inputs` | list of strings | no | `[]` | Input files the worker may rely on. These are also the evidence chain's source set: every number and URL in the worker's output must be traceable to one of these files, or the gate rejects the attempt as fabricated. |
| `acceptance_cmd` | string | yes | `""` | Shell command that decides pass/fail. Exit 0 = pass. The gate runs it after the worker finishes; a non-zero exit rejects the attempt and sends it back with the failure. Validation fails when empty — the gate needs a command. |
| `budget` | object | no | see below | Retry / time / cost limits for the dispatch loop. |
| `worker_hint` | string | no | `""` | Preferred worker name (e.g. `fake`, `codebuddy`, or a generic `label=command` adapter). Empty = let dispatch choose by reputation and free capacity. |

Unknown fields are ignored by the parser, so task books can carry extra
metadata for your own tooling.

## Budget

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `max_retries` | int | `2` | Rework attempts after the first rejection. Each rejection sends the worker back with the gate's reasons. Must be `>= 0`. When retries run out the task is **escalated**, never silently accepted. |
| `max_seconds` | int | `900` | Wall-clock budget for one attempt. |
| `max_cost_usd` | float | `0.0` | Cost ceiling. `0.0` means free workers only. |

## How the fields are used

1. **Prompt rendering** — `title` (or `id`), `spec`, the `inputs` list with an
   explicit "do not invent facts, numbers or links beyond them" instruction,
   and the acceptance command are rendered into the worker prompt.
2. **Gate** — `acceptance_cmd` runs in the work directory; then the evidence
   chain checks the worker's output against `inputs`. Both must pass.
3. **Receipts** — every attempt (accepted, rejected, escalated) is appended
   to `.swarmgate/receipts.jsonl` under the task `id`, and feeds the worker
   reputation file used for future routing.

## Writing a good task book

- Make `acceptance_cmd` deterministic and fast; it is the contract, not a
  suggestion. If a human would eyeball it, encode that check as a command.
- Put every fact the output is allowed to cite into `inputs`. If a number is
  not in an input file, the evidence chain will treat it as fabricated —
  by design.
- Keep `spec` self-contained: the worker may be a small free model with no
  memory of your project. Name the files to create and the exact interface.
- Set `max_cost_usd` to `0.0` (the default) unless you deliberately want paid
  workers in the pool.

See [`examples/fizzbuzz/task.json`](../examples/fizzbuzz/task.json) for a
runnable book and [`examples/evidence-rejection/`](../examples/evidence-rejection/)
for what a rejection looks like.
