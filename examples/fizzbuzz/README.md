# Example: fizzbuzz task book

A complete, runnable task book. From the repository root:

```bash
python3 -m swarmgate.cli run examples/fizzbuzz/task.json --worker fake
```

The working directory defaults to the task book's directory, so the
relative `inputs` and `acceptance_cmd` resolve here. The `fake` worker
writes a canned `solution.py`; the gate then runs the acceptance command
(stdlib `unittest`, no pytest needed) and the evidence chain over the
worker's output, and writes a receipt to `.swarmgate/receipts.jsonl` in
the directory you ran the command from.

Swap `--worker fake` for `--worker codebuddy` to dispatch the same task
book to a real free worker via the CodeBuddy CLI, or use the generic
adapter: `--worker "mine=my-agent-cli {prompt}"`.
