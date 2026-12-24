"""I/O vs CPU classification and a worker-pool schedule simulation.

All data is fictional (NorthHarvest) and offline. Durations are supplied
numbers in milliseconds; nothing here sleeps or touches a network.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Task:
    name: str
    cpu_ms: float
    io_wait_ms: float

    def __post_init__(self):
        if self.cpu_ms < 0 or self.io_wait_ms < 0:
            raise ValueError("durations must be non-negative")
        if self.cpu_ms == 0 and self.io_wait_ms == 0:
            raise ValueError("a task needs some cpu or io time")

    @property
    def total_ms(self):
        return self.cpu_ms + self.io_wait_ms

    @property
    def io_fraction(self):
        return self.io_wait_ms / self.total_ms


def classify(task, io_threshold=0.6, cpu_threshold=0.6):
    """Return 'io-bound', 'cpu-bound', or 'mixed' from the time split."""
    if not (0 < io_threshold <= 1 and 0 < cpu_threshold <= 1):
        raise ValueError("thresholds must be in (0, 1]")
    if task.io_fraction >= io_threshold:
        return "io-bound"
    if task.cpu_ms / task.total_ms >= cpu_threshold:
        return "cpu-bound"
    return "mixed"


def recommend_model(task):
    """Map a classification to a concurrency model, with the reason."""
    kind = classify(task)
    if kind == "io-bound":
        return ("asyncio-or-threads",
                "most time is spent waiting, so overlapping waits wins")
    if kind == "cpu-bound":
        return ("multiprocessing",
                "most time is compute, so separate processes use more cores")
    return ("thread-pool-with-care",
            "mixed work: measure first, then split the hot part out")


def simulate_schedule(tasks, workers):
    """Greedy list scheduling simulation.

    Each task, in order, goes to the worker that becomes free earliest.
    Returns assignments, per-worker finish times, makespan, and utilisation.
    This models CPU-style occupancy: a worker is busy for total_ms.
    """
    if workers < 1:
        raise ValueError("workers must be at least 1")
    free_at = [0.0] * workers
    assignments = []
    for task in tasks:
        worker = min(range(workers), key=lambda i: (free_at[i], i))
        start = free_at[worker]
        finish = start + task.total_ms
        free_at[worker] = finish
        assignments.append((task.name, worker, start, finish))
    makespan = max(free_at) if tasks else 0.0
    busy = sum(t.total_ms for t in tasks)
    utilisation = busy / (workers * makespan) if makespan else 0.0
    return {"assignments": assignments, "worker_finish_ms": free_at,
            "makespan_ms": makespan, "utilisation": utilisation}


def sequential_ms(tasks):
    return sum(t.total_ms for t in tasks)


def speedup(tasks, workers):
    result = simulate_schedule(tasks, workers)
    if result["makespan_ms"] == 0:
        return 1.0
    return sequential_ms(tasks) / result["makespan_ms"]


def io_overlap_estimate(tasks, concurrency):
    """Estimate wall time when I/O waits overlap up to `concurrency` tasks.

    Simplified model: CPU parts serialise on one core, I/O waits overlap in
    waves of `concurrency`. Honest simplification, labelled as an estimate.
    """
    if concurrency < 1:
        raise ValueError("concurrency must be at least 1")
    cpu_total = sum(t.cpu_ms for t in tasks)
    waits = sorted((t.io_wait_ms for t in tasks), reverse=True)
    waves = [waits[i:i + concurrency] for i in range(0, len(waits), concurrency)]
    io_wall = sum(max(w) for w in waves) if waves else 0.0
    return max(cpu_total, io_wall)


def northharvest_tasks():
    return [
        Task("fetch-order", cpu_ms=5, io_wait_ms=120),
        Task("price-basket", cpu_ms=80, io_wait_ms=2),
        Task("fetch-inventory", cpu_ms=4, io_wait_ms=90),
        Task("render-invoice-pdf", cpu_ms=150, io_wait_ms=10),
        Task("send-confirmation", cpu_ms=3, io_wait_ms=60),
        Task("fraud-score", cpu_ms=45, io_wait_ms=45),
    ]
