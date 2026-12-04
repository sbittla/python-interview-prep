"""
Exercise 09 — Static vs Continuous Batching (step simulator)          [Tier: ★ Core]
Chapter 42 · Pattern: discrete-time scheduler simulation · Target time: 30 min

Problem
-------
A GPU decodes one token per active sequence per **step**, for up to ``slots`` sequences at once
(the batch size its memory allows, → §42.12). Each request is ``(rid, arrival_step,
output_tokens)``. Simulate three schedulers and return ``{rid: finish_step}`` plus statistics:

- ``one_at_a_time``: one sequence at a time, in arrival order.
- ``static_batching``: when the GPU is idle, take up to ``slots`` requests that have already
  arrived and run them **until the longest finishes**; finished sequences keep their slot idle.
- ``continuous_batching``: before every step, fill every free slot from the queue (arrival
  order); a sequence leaves the moment it finishes (iteration-level scheduling).

Time is counted in steps. A request admitted at time s that needs n tokens decodes during
steps s + 1 … s + n and finishes at s + n (its answer can be returned then). Report ``latency = finish − arrival``.
``stats(...)`` returns total steps, mean latency and slot utilisation (useful token-steps /
(slots · busy steps)).

Examples
--------
>>> reqs = [("r0", 0, 2), ("r1", 0, 8), ("r2", 0, 2), ("r3", 0, 2)]
>>> static_batching(reqs, slots=2)
{'r0': 2, 'r1': 8, 'r2': 10, 'r3': 10}
>>> continuous_batching(reqs, slots=2)
{'r0': 2, 'r1': 8, 'r2': 4, 'r3': 6}

Constraints
-----------
- ``slots >= 1``; output lengths ≥ 1; prefill is ignored (one decode step per token).

Approach ladder
---------------
1. Brute force — one sequence at a time: throughput 1 token/step; total steps = Σ lengths.
   Why move up: decode is memory-bandwidth-bound (→ §39.7), so a batch of B costs little more
   than one sequence per step.
2. Improved   — static batching: up to B tokens/step, but a batch lasts as long as its longest
   member, so queued requests wait and slots sit idle (here r2 and r3 wait for r1's 8 tokens while
   r0's slot idles for 6 steps).
   O(steps · B) simulation. Why move up: wasted slots and head-of-line latency.
3. Optimal    — continuous batching: refill slots every step. Same O(steps · B) simulation;
   utilisation near 1 while the queue is non-empty, lower mean latency.

Follow-ups
----------
- Real servers also bound the batch by KV-cache memory (paged KV caches allocate it in blocks).
- Prefill of a long prompt stalls everyone's decode step; chunked prefill interleaves it.
- Dynamic batching (wait up to w ms to fill a batch) trades latency for throughput.

Wrong-but-tempting
------------------
- "Bigger static batches always help": they raise throughput but also tail latency.
- Letting a new request join a static batch mid-flight: that *is* continuous batching, and it
  needs per-sequence positions and KV-cache slots.
- Measuring only throughput: report latency percentiles too.
"""
from __future__ import annotations

from collections import deque

Request = tuple[str, int, int]


def _check(reqs: list[Request], slots: int) -> list[Request]:
    if slots < 1 or any(n < 1 for _, _, n in reqs):
        raise ValueError("need slots >= 1 and output_tokens >= 1")
    return sorted(reqs, key=lambda r: (r[1], r[0]))


def one_at_a_time(reqs: list[Request], slots: int = 1) -> dict[str, int]:
    step, done = 0, {}
    for rid, arrival, n in _check(reqs, 1):
        step = max(step, arrival) + n
        done[rid] = step
    return done


def static_batching(reqs: list[Request], slots: int) -> dict[str, int]:
    queue, step, done = deque(_check(reqs, slots)), 0, {}
    while queue:
        step = max(step, queue[0][1])                   # idle until someone has arrived
        batch = []
        while queue and len(batch) < slots and queue[0][1] <= step:
            batch.append(queue.popleft())
        for rid, _, n in batch:
            done[rid] = step + n
        step += max(n for _, _, n in batch)             # the batch lasts as long as its longest
    return done


def continuous_batching(reqs: list[Request], slots: int) -> dict[str, int]:
    queue, step, done = deque(_check(reqs, slots)), 0, {}
    active: dict[str, int] = {}                          # rid -> tokens still to generate
    while queue or active:
        if not active:
            step = max(step, queue[0][1])
        while queue and len(active) < slots and queue[0][1] <= step:
            rid, _, n = queue.popleft()
            active[rid] = n
        step += 1                                        # one decode step for every active seq
        for rid in list(active):
            active[rid] -= 1
            if active[rid] == 0:
                done[rid] = step
                del active[rid]
    return done


def stats(reqs: list[Request], done: dict[str, int], slots: int) -> dict[str, float]:
    total = max(done.values(), default=0)
    lat = [done[r] - a for r, a, _ in reqs]
    work = sum(n for _, _, n in reqs)
    busy = _busy_steps(reqs, done)
    return {"steps": total, "mean_latency": round(sum(lat) / len(lat), 2) if lat else 0.0,
            "max_latency": max(lat, default=0),
            "utilisation": round(work / (slots * busy), 3) if busy else 0.0}


def _busy_steps(reqs: list[Request], done: dict[str, int]) -> int:
    """Steps in which at least one sequence could be decoding (union of [arrival, finish))."""
    spans = sorted((a, done[r]) for r, a, _ in reqs)
    busy, end = 0, -1
    for a, f in spans:
        a = max(a, end)
        if f > a:
            busy += f - a
            end = f
    return busy


def main() -> None:
    reqs = [("r0", 0, 2), ("r1", 0, 8), ("r2", 0, 2), ("r3", 0, 2)]
    for name, fn, slots in [("one at a time", one_at_a_time, 1), ("static B=2", static_batching, 2),
                            ("continuous B=2", continuous_batching, 2)]:
        done = fn(reqs, slots)
        print(f"{name:<15} {done} {stats(reqs, done, slots)}")

    mixed = [(f"q{i:02d}", i // 4, [3, 30, 5, 8, 2, 12][i % 6]) for i in range(24)]
    print("\n24 requests, 4 arriving per step, lengths cycling 3/30/5/8/2/12:")
    for name, fn, slots in [("one at a time", one_at_a_time, 1), ("static B=8", static_batching, 8),
                            ("continuous B=8", continuous_batching, 8)]:
        print(f"  {name:<15} {stats(mixed, fn(mixed, slots), slots)}")
    print("late arrival (idle gap):", continuous_batching([("a", 0, 2), ("b", 10, 1)], 2))


if __name__ == "__main__":
    main()
