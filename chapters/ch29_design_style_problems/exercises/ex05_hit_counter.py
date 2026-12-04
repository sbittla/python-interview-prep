"""
Exercise 05 — Hit Counter                          [Tier: ★ Core]
Chapter 29 · Pattern: queue / circular buckets · Target time: 20 min

Problem
-------
Count hits received in the last 300 seconds.

    hc = HitCounter(window=300)
    hc.hit(timestamp)           -> None   (timestamps in whole seconds, non-decreasing)
    hc.get_hits(timestamp)      -> int    hits with  timestamp - window < t <= timestamp

Implement a plain deque version, a ring of `window` buckets (fixed memory however many
hits arrive per second), and a compressed deque of (second, count) pairs.

Examples
--------
>>> hc = HitCounterBuckets()
>>> for t in (1, 2, 3): hc.hit(t)
>>> hc.get_hits(4), hc.get_hits(300), hc.get_hits(301), hc.get_hits(302)
(3, 3, 2, 1)

Constraints
-----------
- 1 <= timestamp <= 2 * 10**9; calls arrive in chronological order.
- Possibly many hits in the same second (think: 10**6 hits/s).

Hints
-----
- In the bucket version, a slot is "live" if `timestamp - times[i] < window`.
- A compressed deque of (second, count) pairs is a nice middle ground.

Follow-ups
----------
- Concurrent hits: lock per slot, or per-thread counters summed on read.
- Hits per minute/hour/day at once (multiple ring buffers at different resolutions).
"""
from __future__ import annotations

from collections import deque


class HitCounterBrute:
    def __init__(self, window: int = 300) -> None:
        raise NotImplementedError("TODO")

    def hit(self, timestamp: int) -> None:
        raise NotImplementedError("TODO")

    def get_hits(self, timestamp: int) -> int:
        raise NotImplementedError("TODO")


class HitCounterDeque:
    """Rung 2: one deque entry per hit."""

    def __init__(self, window: int = 300) -> None:
        raise NotImplementedError("TODO")

    def hit(self, timestamp: int) -> None:
        raise NotImplementedError("TODO")

    def get_hits(self, timestamp: int) -> int:
        raise NotImplementedError("TODO")


class HitCounterQueue:
    """Deque of (second, count) pairs: exact, and compact when many hits share a second."""

    def __init__(self, window: int = 300) -> None:
        raise NotImplementedError("TODO")

    def _evict(self, timestamp: int) -> None:
        raise NotImplementedError("TODO")

    def hit(self, timestamp: int) -> None:
        raise NotImplementedError("TODO")

    def get_hits(self, timestamp: int) -> int:
        raise NotImplementedError("TODO")


class HitCounterBuckets:
    """Rung 3: ring of `window` one-second buckets."""

    def __init__(self, window: int = 300) -> None:
        raise NotImplementedError("TODO")

    def hit(self, timestamp: int) -> None:
        raise NotImplementedError("TODO")

    def get_hits(self, timestamp: int) -> int:
        raise NotImplementedError("TODO")


def main() -> None:
    hits = [1, 2, 3, 3, 3, 300, 301, 450, 600]
    queries = [3, 4, 300, 301, 302, 450, 600, 601, 899, 900, 1000]
    for cls in (HitCounterBrute, HitCounterDeque, HitCounterBuckets, HitCounterQueue):
        hc = cls()
        answers = []
        hi = 0
        for q in queries:
            while hi < len(hits) and hits[hi] <= q:
                hc.hit(hits[hi])
                hi += 1
            answers.append(hc.get_hits(q))
        print(f"{cls.__name__:<17} {answers}")

    # Burst: one million hits in one second costs the bucket version no extra memory.
    hc = HitCounterBuckets(window=60)
    for _ in range(1_000_000):
        hc.hit(10)
    print("burst of 1e6 hits at t=10 -> get_hits(69) =", hc.get_hits(69),
          " get_hits(70) =", hc.get_hits(70), " slots used:", len(hc.counts))


if __name__ == "__main__":
    main()
