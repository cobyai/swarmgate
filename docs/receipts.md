# Receipt ledger reference

Every dispatch attempt appends one JSON object per line to
`.swarmgate/receipts.jsonl`. The ledger is append-only: a rejected attempt
and the retry that follows it are separate lines, so the full history of a
task — including how many times it bounced — can be replayed from the file
alone.

## Fields

| Field | Type | Meaning |
| --- | --- | --- |
| `ts` | int | Unix timestamp (seconds) when the attempt finished. |
| `task_id` | string | The `id` from the task book. |
| `worker` | string | Worker label that made the attempt (model × account). |
| `verdict` | string | `accepted`, `rejected`, or `escalated` (retry budget exhausted; never silently accepted). |
| `duration_s` | float | Wall-clock seconds the attempt took. |
| `usage` | object | Worker-reported usage (tokens, credits, …); `{}` when the worker reports none. |
| `rejections` | int | How many times this task had already been rejected before this attempt. |
| `reasons` | list of string | Gate rejection reasons for this attempt; empty when accepted. |

Example line:

```json
{"ts": 1798765432, "task_id": "fizzbuzz-001", "worker": "fake", "verdict": "accepted", "duration_s": 0.42, "usage": {}, "rejections": 0, "reasons": []}
```

## Reading it back

```bash
python3 -m swarmgate.cli receipts
```

summarises the ledger per worker: attempts, accepted, rejected, and total
duration. The same data feeds the worker reputation files — first-pass rate
and recorded flaw tags are derived from these receipts, not from the
worker's own claims.
