# Free-capacity registry reference

The registry (`data/free_tiers.yaml`) is the public inventory of free worker
capacity swarmgate can dispatch to: what exists, how much there is, and when
it resets. It is maintained in the open — entries go stale, so corrections
by pull request are welcome. This page describes the file format exactly as
`swarmgate/quota.py` parses it today.

## Format

A top-level YAML list of flat string maps. The core ships a tiny parser for
this subset (zero dependencies), so keep entries flat: `- name: ...` followed
by indented `key: value` lines, no nesting, no lists inside an entry.

```yaml
- name: example-free
  provider: Example
  model: example-model
  quota: 1000 requests/day
  reset: daily
  reset_hours: 24
  verified: 2026-12-30
  priority: 50
  notes: What a dispatcher should know before routing work here.
```

## Fields

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `name` | string | `""` | Registry identifier for the tier. |
| `provider` | string | `""` | Who offers the capacity. |
| `model` | string | `""` | Model the quota applies to. |
| `quota` | string | `""` | Human-readable amount, e.g. `1000 requests/day`. Not parsed. |
| `reset` | string | `""` | Reset cadence in words: `daily`, `monthly`, `promo-period`, `n/a`. |
| `reset_hours` | number | `24` | Hours until the quota refreshes; the scheduling key. |
| `verified` | string | `""` | Date the entry was last checked against the provider. |
| `priority` | integer | `50` | Tie-breaker when reset times match; lower burns earlier. |
| `notes` | string | `""` | Caveats a dispatcher should know. |

Unknown keys are ignored, and missing keys fall back to the defaults above,
so a minimal entry needs only the fields you actually know — but an entry
without `verified` is a rumor, not capacity.

## Burn order

`burn_order(tiers)` sorts by `(reset_hours, priority)`: soonest-resetting
quota first, because unused free capacity evaporates at reset. `python3 -m
swarmgate.cli quota` prints the registry in that order.

## Limits, honestly

- The registry is a snapshot, not a probe: it records what was verified on
  the `verified` date, not what is left right now. Live probing is a v0.2
  roadmap item.
- `quota` is free text for humans; scheduling uses only `reset_hours` and
  `priority`.
- Nothing here reserves capacity. A tier can be exhausted or withdrawn by
  its provider between verification and dispatch; the gate and the receipt
  ledger are what catch that, not the registry.
