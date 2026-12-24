import pytest
from concurrency_io_cpu.core import (Task, classify, recommend_model,
    simulate_schedule, sequential_ms, speedup, io_overlap_estimate,
    northharvest_tasks)

def test_io_bound_classification():
    assert classify(Task("fetch", 5, 120)) == "io-bound"

def test_cpu_bound_classification():
    assert classify(Task("render", 150, 10)) == "cpu-bound"

def test_mixed_classification():
    assert classify(Task("score", 45, 45)) == "mixed"

def test_exact_threshold_is_io_bound():
    assert classify(Task("edge", 40, 60)) == "io-bound"

def test_io_fraction():
    assert Task("x", 25, 75).io_fraction == pytest.approx(0.75)

def test_total_ms():
    assert Task("x", 25, 75).total_ms == 100

def test_negative_duration_rejected():
    with pytest.raises(ValueError):
        Task("bad", -1, 10)

def test_zero_task_rejected():
    with pytest.raises(ValueError):
        Task("bad", 0, 0)

def test_bad_threshold_rejected():
    with pytest.raises(ValueError):
        classify(Task("x", 1, 1), io_threshold=0)

def test_recommend_io():
    model, _ = recommend_model(Task("fetch", 5, 120))
    assert model == "asyncio-or-threads"

def test_recommend_cpu():
    model, _ = recommend_model(Task("render", 150, 10))
    assert model == "multiprocessing"

def test_recommend_mixed():
    model, _ = recommend_model(Task("score", 45, 45))
    assert model == "thread-pool-with-care"

def test_schedule_single_worker_is_sequential():
    tasks = northharvest_tasks()
    r = simulate_schedule(tasks, 1)
    assert r["makespan_ms"] == sequential_ms(tasks)

def test_schedule_assigns_every_task_once():
    tasks = northharvest_tasks()
    r = simulate_schedule(tasks, 3)
    assert sorted(a[0] for a in r["assignments"]) == sorted(t.name for t in tasks)

def test_schedule_no_overlap_on_a_worker():
    r = simulate_schedule(northharvest_tasks(), 2)
    by_worker = {}
    for name, w, start, finish in r["assignments"]:
        for s2, f2 in by_worker.get(w, []):
            assert finish <= s2 or start >= f2
        by_worker.setdefault(w, []).append((start, finish))

def test_more_workers_never_worse_makespan():
    tasks = northharvest_tasks()
    makespans = [simulate_schedule(tasks, w)["makespan_ms"] for w in (1, 2, 3, 6)]
    assert makespans == sorted(makespans, reverse=True)

def test_utilisation_between_zero_and_one():
    r = simulate_schedule(northharvest_tasks(), 3)
    assert 0 < r["utilisation"] <= 1

def test_empty_schedule():
    r = simulate_schedule([], 4)
    assert r["makespan_ms"] == 0 and r["assignments"] == []

def test_workers_must_be_positive():
    with pytest.raises(ValueError):
        simulate_schedule(northharvest_tasks(), 0)

def test_speedup_at_least_one():
    assert speedup(northharvest_tasks(), 3) >= 1.0

def test_io_overlap_beats_sequential_for_io_tasks():
    tasks = [Task(f"fetch-{i}", 5, 100) for i in range(10)]
    assert io_overlap_estimate(tasks, 10) < sequential_ms(tasks)

def test_io_overlap_cpu_floor():
    tasks = [Task("render", 200, 0)]
    assert io_overlap_estimate(tasks, 8) == 200
