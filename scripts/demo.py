import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from concurrency_io_cpu.core import northharvest_tasks, classify, recommend_model, simulate_schedule, sequential_ms, io_overlap_estimate
tasks = northharvest_tasks()
for t in tasks:
    model, why = recommend_model(t)
    print(f"{t.name:22s} cpu={t.cpu_ms:6.0f}ms io={t.io_wait_ms:6.0f}ms -> {classify(t):9s} model={model}")
for workers in (1, 2, 3, 6):
    r = simulate_schedule(tasks, workers)
    print(f"workers={workers} makespan={r['makespan_ms']:.0f}ms utilisation={r['utilisation']:.2f}")
print(f"sequential={sequential_ms(tasks):.0f}ms io-overlap(concurrency=6) estimate={io_overlap_estimate(tasks, 6):.0f}ms")
print("Note: deterministic simulation from supplied durations, not a benchmark.")
