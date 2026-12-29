# Evidence chain

Tests check code; the evidence chain checks *facts*. When a worker's output
contains a URL or a number, swarmgate requires that claim to be traceable to
the task's input files. Anything untraceable is treated as fabricated and the
attempt is rejected and sent back — no human has to spot the invented
statistic by eye.

This page describes exactly what the checker in `swarmgate/evidence.py`
does today, including its limits, so task authors can write inputs that pass
and workers can predict rejections.

## What is checked

`check_output(output_text, input_texts)` extracts two kinds of claims from
the worker's output and verifies each against the concatenated input corpus:

| Claim | Extraction | Pass condition |
| --- | --- | --- |
| URLs | `https?://…` up to whitespace or `)]"'<>`; trailing `.,;` stripped | The exact URL string appears somewhere in the inputs |
| Numbers | Standalone numerals, optionally with `,` thousand separators, a decimal part, and a trailing `%` | The normalized number appears among the numbers extracted from the inputs |

Normalization is deliberately small: thousand separators are removed
(`1,234` in the output matches `1234` in the input) and a trailing percent
sign is dropped (`30%` matches `30`). Nothing else is rewritten — `30.0`
does **not** match `30`, and a URL with a different query string does not
match the bare URL.

## The report

The checker returns an `EvidenceReport`:

- `checked_urls` / `checked_numbers` — how many distinct claims were found
  in the output (duplicates are checked once).
- `missing_urls` / `missing_numbers` — the claims with no source in the
  inputs, sorted.
- `ok` — true only when both missing lists are empty.
- `reasons()` — one human-readable line per missing claim, e.g.
  `evidence: number not found in inputs: 30`. These lines are what the
  worker sees in the rejection / rework order, and what lands in the
  receipt ledger (see [receipts.md](receipts.md)).

## Worked example

The bundled example in `examples/evidence-rejection/` runs this end to end:
the input brief mentions a price but no discount, the worker invents a
"30% discount", the gate rejects the attempt citing the untraceable `30`,
and the task escalates instead of shipping the fabricated number.

```bash
python3 examples/evidence-rejection/demo.py
```

## Limits (read before relying on it)

- **Presence, not truth.** A number that appears in the inputs passes even
  if the worker uses it in a wrong claim. The chain proves traceability,
  not correctness.
- **Derived numbers fail.** Sums, ratios, and unit conversions computed by
  the worker are not in the inputs, so they are rejected. If a task needs
  derived figures, put the expected results (or the raw operands *and* an
  acceptance command that recomputes them) in the task book — see
  [task-book.md](task-book.md).
- **Only URLs and numbers.** Names, dates written as words, and qualitative
  claims are not checked. Pair the evidence chain with an acceptance
  command for anything else that must hold.
- **Exact string match for URLs.** Redirects, `www.` prefixes, and
  tracking parameters all count as different URLs.

## Writing inputs that pass

1. Include every figure and link the output is allowed to cite, verbatim,
   in an input file listed in the task book.
2. Prefer one canonical form per number (with or without separators) so
   normalization surprises don't bite.
3. If the worker must compute, say so in the spec and let the acceptance
   command verify the arithmetic; keep the evidence chain for cited facts.
