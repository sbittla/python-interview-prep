"""
Exercise 06 — Time-Based Key-Value Store           [Tier: ★ Core]
Chapter 29 · Pattern: hash map of sorted lists + binary search · Target time: 20 min

Problem
-------
Build a store that keeps every version of a key:

    tm = TimeMap()
    tm.set(key, value, timestamp)   -> None
    tm.get(key, timestamp)          -> the value set at the largest timestamp_prev <= timestamp,
                                       or "" if there is none

Calls to `set` for the same key arrive with strictly increasing timestamps (the common
interview assumption). Extension: `set_any_order` accepts out-of-order timestamps, and
`history(key, t1, t2)` lists every (timestamp, value) with t1 <= timestamp <= t2.

Examples
--------
>>> tm = TimeMap()
>>> tm.set("cfg", "v1", 10); tm.set("cfg", "v2", 20)
>>> tm.get("cfg", 5), tm.get("cfg", 10), tm.get("cfg", 15), tm.get("cfg", 99)
('', 'v1', 'v1', 'v2')

Constraints
-----------
- Up to 2 * 10**5 calls; timestamps are positive integers.

Hints
-----
- `i = bisect_right(times, t)`; the answer is `values[i - 1]` when i > 0.
- For out-of-order inserts use `bisect.insort` (O(n) insert) or note that a balanced tree
  / skip list would make it O(log n).

Follow-ups
----------
- Memory limits: keep only the last N versions, or versions newer than a TTL.
- This is exactly how MVCC databases answer "read as of snapshot time T".
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import defaultdict


class TimeMapBrute:
    def __init__(self) -> None:
        raise NotImplementedError("TODO")

    def set(self, key: str, value: str, timestamp: int) -> None:
        raise NotImplementedError("TODO")

    def get(self, key: str, timestamp: int) -> str:
        raise NotImplementedError("TODO")


class TimeMapBackward:
    """Rung 2: scan from the newest version; O(v) worst case."""

    def __init__(self) -> None:
        raise NotImplementedError("TODO")

    def set(self, key: str, value: str, timestamp: int) -> None:
        raise NotImplementedError("TODO")

    def get(self, key: str, timestamp: int) -> str:
        raise NotImplementedError("TODO")


class TimeMap:
    def __init__(self) -> None:
        raise NotImplementedError("TODO")

    def set(self, key: str, value: str, timestamp: int) -> None:
        raise NotImplementedError("TODO")

    def set_any_order(self, key: str, value: str, timestamp: int) -> None:
        raise NotImplementedError("TODO")

    def get(self, key: str, timestamp: int) -> str:
        raise NotImplementedError("TODO")

    def history(self, key: str, t1: int, t2: int) -> list[tuple[int, str]]:
        raise NotImplementedError("TODO")


def main() -> None:
    for cls in (TimeMapBrute, TimeMapBackward, TimeMap):
        tm = cls()
        tm.set("cfg", "v1", 10)
        tm.set("cfg", "v2", 20)
        tm.set("cfg", "v3", 30)
        print(f"{cls.__name__:<15}", [tm.get("cfg", t) for t in (5, 10, 15, 20, 29, 30, 99)],
              "missing key ->", repr(tm.get("nope", 10)))

    tm = TimeMap()
    for t, v in [(5, "a"), (1, "b"), (3, "c"), (3, "C")]:
        tm.set_any_order("k", v, t)
    print("out-of-order inserts -> versions:", tm.history("k", 0, 100))
    print("history(k, 2, 4):", tm.history("k", 2, 4))
    try:
        tm.set("k", "late", 4)
    except ValueError as exc:
        print("strict set rejects old timestamp:", exc)


if __name__ == "__main__":
    main()
