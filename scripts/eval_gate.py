import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from concurrency_io_cpu.core import Task, classify, simulate_schedule, northharvest_tasks
assert classify(Task("fetch", 5, 120)) == "io-bound"
assert classify(Task("render", 150, 10)) == "cpu-bound"
tasks = northharvest_tasks()
assert simulate_schedule(tasks, 3)["makespan_ms"] < simulate_schedule(tasks, 1)["makespan_ms"]
print("PASS concurrency io/cpu gate: classification and schedule behave as modelled")
