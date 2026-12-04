# Example: fizzbuzz task book

A complete, runnable task book. From this directory:

```bash
python -m swarmgate.cli run task.json --worker fake --workdir .
```

The `fake` worker writes a canned `solution.py`; the gate then runs the
acceptance command (`pytest tests/`) and the evidence chain over the
worker's output. Swap `--worker fake` for `--worker codebuddy` to dispatch
the same task book to a real free worker via the CodeBuddy CLI.
