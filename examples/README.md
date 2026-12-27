# Examples

Two runnable examples, no API key and no dependencies beyond Python 3.10+.
Run them from the repository root.

| Example | Shows | Run |
| --- | --- | --- |
| [`fizzbuzz/`](fizzbuzz/) | The happy path: a task book (spec, input files, acceptance tests, budget) dispatched to a worker, gated, accepted, and receipted | `python3 -m swarmgate.cli run examples/fizzbuzz/task.json --worker fake` |
| [`evidence-rejection/`](evidence-rejection/) | The other half: a worker that fabricates a number ("30% off") is rejected by the evidence chain even though its acceptance command passes, the flaw lands on its reputation file, and the task escalates after the retry budget | `python3 examples/evidence-rejection/demo.py` |

Both use a fake worker with canned output, so they run offline and
deterministically. To gate a real cheap/free model, swap the fake worker for
a real adapter (`CodeBuddyAdapter`, `GenericCLIAdapter`) — the task book,
gate, and receipt stay the same. See
[`docs/task-book.md`](../docs/task-book.md) for every task-book field.
