# Example: evidence-chain rejection

The fizzbuzz example shows an accepted task. This one shows the other
half of swarmgate: a worker whose output **fabricates a fact** gets
rejected even though its acceptance command passes.

```bash
python3 examples/evidence-rejection/demo.py
```

A fake worker summarises a pricing note ("Pro costs 49 USD/month, no
discounts") but invents "now 30% off!". The number `30` appears nowhere
in the task's input files, so the evidence chain flags it, the attempt
is rejected with the reason attached, the flaw (`fabricates-numbers`)
is recorded on the worker's reputation file, and after the retry budget
the task is **escalated** — never silently accepted.

Swap `FakeWorker` for a real adapter (`CodeBuddyAdapter`,
`GenericCLIAdapter`) to gate a real cheap/free model the same way.
