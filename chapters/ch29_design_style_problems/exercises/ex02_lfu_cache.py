"""
Exercise 02 — LFU Cache                            [Tier: ◆ Extended]
Chapter 29 · Pattern: hash map of frequency buckets · Target time: 35 min

Problem
-------
Design a fixed-capacity cache that evicts the *least frequently used* key. Every
successful `get` and every `put` increments the key's use count. When several keys share
the minimum count, evict the one among them that was used least recently.

    cache = LFUCache(capacity)
    cache.get(key)        -> value, or -1 if absent
    cache.put(key, value) -> None

Examples
--------
>>> c = LFUCache(2)
>>> c.put(1, 1); c.put(2, 2); c.get(1)     # freq(1)=2, freq(2)=1
1
>>> c.put(3, 3)                             # evicts key 2 (lowest frequency)
>>> c.get(2), c.get(3)
(-1, 3)

Constraints
-----------
- 0 <= capacity <= 10**4 (capacity 0 stores nothing).
- get and put must be O(1) average time.

Hints
-----
- Write one helper `_touch(key)` that bumps a key's frequency; both get and put use it.
- After a brand-new insert, `min_freq` is always 1.
- Delete empty buckets so `freq -> keys` never holds empty OrderedDicts.

Follow-ups
----------
- How would you age frequencies so a key that was hot last week can be evicted? (Decay
  counters periodically, or use a window-TinyLFU style admission policy.)
- Compare LRU vs LFU hit rate on a scan-heavy workload (LFU resists one-off scans).
"""
from __future__ import annotations

import heapq
from collections import OrderedDict, defaultdict
from typing import Any, Hashable


class LFUCacheBrute:
    """Rung 1: scan for the (freq, tick) minimum on eviction."""

    def __init__(self, capacity: int) -> None:
        raise NotImplementedError("TODO")

    def get(self, key: Hashable) -> Any:
        raise NotImplementedError("TODO")

    def put(self, key: Hashable, value: Any) -> None:
        raise NotImplementedError("TODO")


class LFUCacheHeap:
    """Rung 2: heap of (freq, tick, key) with lazy deletion. O(log H) per operation."""

    def __init__(self, capacity: int) -> None:
        raise NotImplementedError("TODO")

    def _touch(self, key: Hashable) -> None:
        raise NotImplementedError("TODO")

    def get(self, key: Hashable) -> Any:
        raise NotImplementedError("TODO")

    def put(self, key: Hashable, value: Any) -> None:
        raise NotImplementedError("TODO")


class LFUCache:
    """Rung 3: O(1) per operation with frequency buckets."""

    def __init__(self, capacity: int) -> None:
        raise NotImplementedError("TODO")

    def _touch(self, key: Hashable) -> None:
        raise NotImplementedError("TODO")

    def get(self, key: Hashable) -> Any:
        raise NotImplementedError("TODO")

    def put(self, key: Hashable, value: Any) -> None:
        raise NotImplementedError("TODO")

    def snapshot(self) -> dict[int, list]:
        """freq -> keys (oldest first); handy for tests and debugging."""
        raise NotImplementedError("TODO")


def main() -> None:
    ops = [("put", 1, 1), ("put", 2, 2), ("get", 1), ("put", 3, 3), ("get", 2),
           ("get", 3), ("put", 4, 4), ("get", 1), ("get", 3), ("get", 4)]
    for cls in (LFUCacheBrute, LFUCacheHeap, LFUCache):
        c = cls(2)
        gets = []
        for op, *args in ops:
            result = getattr(c, op)(*args)
            if op == "get":
                gets.append(result)
        print(f"{cls.__name__:<14} gets={gets}")

    c = LFUCache(3)
    for k in "abc":
        c.put(k, k.upper())
    c.get("a"); c.get("a"); c.get("b")
    print("buckets before insert d:", c.snapshot(), "min_freq =", c.min_freq)
    c.put("d", "D")                        # evicts c (freq 1, the only one)
    print("buckets after insert d: ", c.snapshot(), "min_freq =", c.min_freq)

    zero = LFUCache(0)
    zero.put("x", 1)
    print("capacity 0 get ->", zero.get("x"))


if __name__ == "__main__":
    main()
