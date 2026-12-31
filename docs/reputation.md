# Worker reputation reference

Every gated attempt teaches swarmgate something about the worker that made
it. `swarmgate/reputation.py` keeps that record in a single JSON file so
routing improves with use: proven workers get work first, untested workers
get one exploratory slot, and known flaws are stapled to future rework
orders. This page describes the store exactly as implemented today.

## File format

One JSON object keyed by worker name. The parent directory is created on
open; the file is rewritten after every recorded attempt.

```json
{
  "cheap-model-a": {
    "attempts": 12,
    "accepted": 9,
    "rejections": 3,
    "flaws": {"invented-number": 2, "missing-citation": 1}
  }
}
```

| Field | Meaning |
| --- | --- |
| `attempts` | Total gated attempts recorded for the worker. |
| `accepted` | Attempts that passed the gate. |
| `rejections` | Attempts the gate sent back. |
| `flaws` | Count per flaw tag, e.g. `invented-number`. Tags are free-form strings supplied by the gate. |

## Recording

`record(worker, accepted, flaw_tags=None)` increments `attempts`, then
`accepted` or `rejections`, adds one to each flaw tag, saves, and returns
the worker's entry. A worker with no history starts from all zeros.

## Reading

`stats(worker)` returns `worker`, `attempts`, `accepted`, `rejections`,
`first_pass_rate` (`accepted / attempts`, rounded to 3 decimals, or `None`
when the worker has no attempts), and `flaws` ordered most-common first.

`known_flaws(worker)` returns just the flaw tag names, in the order they
were first recorded — this is the list attached to a rework order so the
worker is told what it got wrong last time. Unknown workers return `[]`.

## Routing

`recommend(workers)` sorts a candidate list into dispatch order:

1. **Proven** workers (`first_pass_rate >= 0.5`), best rate first, then
   most attempts.
2. **Untested** workers (no attempts) — one exploratory slot, ahead of
   known-bad workers so new capacity still gets discovered.
3. **Known-bad** workers (`first_pass_rate < 0.5`), best rate first, then
   most attempts.

The store only ranks; it never removes a worker from the list. Deciding
that a worker is too unreliable to use at all stays with the operator.
