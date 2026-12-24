# Jagadish-system-design-deep-concurrency-io-cpu-lab

By Aventure Cloud

## Concurrency: I/O-Bound vs CPU-Bound Work

Classifying NorthHarvest order-pipeline tasks by waiting time versus compute time, recommending a concurrency model, and simulating a worker-pool schedule (greedy list scheduling) to estimate makespan and utilisation.

All data is fictional (NorthHarvest) and offline. Standard library only;
no keys, no live services.

## Run it

```bash
python3 scripts/demo.py
python3 scripts/eval_gate.py
uv run --with pytest python -m pytest -q
```

The demo prints the real behaviour of the code. The evaluation gate checks
that behaviour and prints PASS only when every check holds.

## Layout

- `concurrency_io_cpu/core.py` — the implementation
- `tests/test_core.py` — the test suite
- `scripts/demo.py` — runnable demonstration
- `scripts/eval_gate.py` — evaluation gate

## Honest limits

A deterministic arithmetic simulation. It does not run real threads, processes, or network calls, and its makespan is an estimate from the supplied durations, not a measured benchmark.
