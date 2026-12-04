"""
Exercise 08 — Task Scheduler and Job Queue         [Tier: ★ Core]
Chapter 29 · Pattern: heap keyed by (time, priority, seq) · Target time: 35 min

Problem
-------
Part A — cooldown scheduling. Given task labels (e.g. "AAABBC") and a cooldown n, the
same label cannot run twice within n time units. Each time unit runs one task or idles.
Return the minimum number of time units, `least_interval(tasks, n)`.

Part B — a timer-driven job queue (the core of cron, Celery beat, `sched`):

    js = JobScheduler()
    job_id = js.schedule(name, run_at, priority=0, every=None)   # every = repeat period
    js.cancel(job_id)                -> bool
    js.run_until(t)                  -> list of (time, name) executed with time <= t,
                                        ordered by time, then priority (lower first),
                                        then submission order
    js.pending()                     -> number of live scheduled jobs

Examples
--------
>>> least_interval("AAABBC", 2)      # A B C A B _ A
7
>>> js = JobScheduler()
>>> _ = js.schedule("backup", 10); _ = js.schedule("email", 5)
>>> js.run_until(10)
[(5, 'email'), (10, 'backup')]

Constraints
-----------
- Part A: up to 10**4 tasks, 26 labels, 0 <= n <= 100.
- Part B: up to 10**5 jobs; cancellation must not be O(n).

Hints
-----
- The `seq` counter in the heap tuple makes ordering total and stable, and stops Python
  from ever comparing two payload objects.
- Keep `pending()` correct under lazy deletion by tracking a live set.

Follow-ups
----------
- Job dependencies (run B only after A): topological order (Kahn) feeding the heap.
- Workers and retries with exponential backoff: re-schedule failed jobs at now + 2**k.
- Persisting the queue so a crash does not lose jobs.
"""
from __future__ import annotations

import heapq
from bisect import insort
from collections import Counter, deque


def least_interval_sim(tasks: str, n: int) -> int:
    """Rung 1: simulate time with a max-heap and a cooldown queue."""
    raise NotImplementedError("TODO")


def least_interval(tasks: str, n: int) -> int:
    """Rung 2: closed-form count."""
    raise NotImplementedError("TODO")


# provided
def schedule_order(tasks: str, n: int) -> str:
    """One optimal schedule as a string, '_' = idle (used for the demo)."""
    counts = Counter(tasks)
    ready_at = {t: 0 for t in counts}
    out = []
    time = 0
    while counts:
        ready = [t for t in counts if ready_at[t] <= time]
        if ready:
            # most remaining first; ties alphabetical for determinism
            t = min(ready, key=lambda x: (-counts[x], x))
            out.append(t)
            counts[t] -= 1
            if not counts[t]:
                del counts[t]
            ready_at[t] = time + n + 1
        else:
            out.append("_")
        time += 1
    return "".join(out)


class JobSchedulerSorted:
    """Part B rung 1: one sorted list. O(n) schedule, cancel and pop-front."""

    def __init__(self) -> None:
        # entries: (run_at, priority, seq, job_id, name, every)
        raise NotImplementedError("TODO")

    def _insert(self, run_at, priority, job_id, name, every) -> None:
        raise NotImplementedError("TODO")

    def schedule(self, name: str, run_at: float, priority: int = 0,
                 every: float | None = None) -> int:
        raise NotImplementedError("TODO")

    def cancel(self, job_id: int) -> bool:
        raise NotImplementedError("TODO")

    def pending(self) -> int:
        raise NotImplementedError("TODO")

    def run_until(self, t: float) -> list[tuple[float, str]]:
        raise NotImplementedError("TODO")


class JobScheduler:
    def __init__(self) -> None:
        raise NotImplementedError("TODO")

    def schedule(self, name: str, run_at: float, priority: int = 0,
                 every: float | None = None) -> int:
        raise NotImplementedError("TODO")

    def _push(self, run_at: float, priority: int, job_id: int) -> None:
        raise NotImplementedError("TODO")

    def cancel(self, job_id: int) -> bool:
        raise NotImplementedError("TODO")

    def pending(self) -> int:
        raise NotImplementedError("TODO")

    def run_until(self, t: float) -> list[tuple[float, str]]:
        raise NotImplementedError("TODO")


def main() -> None:
    cases = [("AAABBC", 2), ("AAABBB", 2), ("AAABBB", 0), ("ABCDEF", 2), ("AAAA", 3), ("", 5)]
    print(f"{'tasks':<8} {'n':>2}  sim  formula  schedule")
    for tasks, n in cases:
        print(f"{tasks!r:<8} {n:>2}  {least_interval_sim(tasks, n):>3}  {least_interval(tasks, n):>7}"
              f"  {schedule_order(tasks, n)}")

    for cls in (JobSchedulerSorted, JobScheduler):
        print(f"--- {cls.__name__}")
        demo_jobs(cls)


def demo_jobs(cls) -> None:
    js = cls()
    js.schedule("backup", 10)
    js.schedule("email", 5)
    js.schedule("report", 10, priority=-1)          # same time as backup, higher priority
    hb = js.schedule("heartbeat", 0, every=4)
    tmp = js.schedule("temp-cleanup", 7)
    print("cancel temp-cleanup:", js.cancel(tmp), " cancel again:", js.cancel(tmp))
    print("run_until(10):", js.run_until(10))
    js.cancel(hb)
    js.schedule("late", 11)
    print("after cancelling heartbeat, run_until(20):", js.run_until(20))
    print("pending:", js.pending())


if __name__ == "__main__":
    main()
