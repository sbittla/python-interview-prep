"""
Exercise 046 — Search a Sorted Array of Unknown Length       [Tier: ○ Reference]
Chapter 45 · Binary search · Intermediate · Pattern: Exponential (galloping) bound + binary search · Target time: 20 min

Problem
-------
A sorted list of distinct integers is hidden behind a reader: `reader.get(i)` returns
the value at index i, or OUT_OF_RANGE (2^31 - 1, larger than every real value) when i
is past the end. You do not know the length. Return the index of `target`, or -1, using
O(log p) reads, where p is the target's position.
(Resembles the well-known "Search in a Sorted Array of Unknown Size" problem.)

Examples
--------
>>> solve(Reader([-1, 0, 3, 5, 9, 12]), 9)
4
>>> solve(Reader([-1, 0, 3, 5, 9, 12]), 2)
-1
>>> solve(Reader([]), 7)
-1

Constraints
-----------
- 0 <= hidden length <= 10^6; values distinct, -10^4 <= value < 2^31 - 1
- Reads are the cost measure.

Hidden edge cases
-----------------
- Empty array: the very first read is OUT_OF_RANGE.
- Target at index 0, or at the last index.
- Target larger than every value: the galloping stops at the sentinel.
- Target smaller than every value.

Hints
-----
1. Double an upper bound hi = 1, 2, 4, ... until reader.get(hi) >= target.
2. The sentinel compares greater than any target, so out-of-range reads need no
   special case inside the binary search.

Follow-ups
----------
- Infinite sorted stream (no sentinel at all): identical algorithm.
- Galloping is the same idea Timsort uses when merging runs.

Common wrong answers
--------------------
- Starting the binary search at 0 instead of hi // 2 (correct, but wastes reads).
- Doubling from hi = 0 (stays 0 forever).
- Stopping the gallop on the first OUT_OF_RANGE read and reporting "not found": the
  target may sit between hi // 2 and the end, so you must still binary search.
"""
from __future__ import annotations

from typing import Sequence

OUT_OF_RANGE = 2**31 - 1


class Reader:
    """Hides the list; counts reads."""

    def __init__(self, values: Sequence[int]) -> None:
        self._values = list(values)
        self.reads = 0

    def get(self, i: int) -> int:
        self.reads += 1
        return self._values[i] if 0 <= i < len(self._values) else OUT_OF_RANGE


def brute_force(reader: Reader, target: int) -> int:
    raise NotImplementedError("TODO")


def length_first(reader: Reader, target: int) -> int:
    """Find n by galloping + binary search, then binary search the target in [0, n)."""
    raise NotImplementedError("TODO")


def solve(reader: Reader, target: int) -> int:
    """Gallop until get(hi) >= target, then binary search [hi // 2, hi]."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(reader, target):
    raise NotImplementedError("TODO")


def main() -> None:
    data = [-1, 0, 3, 5, 9, 12]
    for target in (9, 2, -1, 12, 13, -5):
        r = Reader(data)
        print(f"find {target} in {data}: index {solve(r, target)}, reads used: {r.reads}")
    r = Reader([])
    print(f"find 7 in []: index {solve(r, 7)}, reads used: {r.reads}")
    big = list(range(0, 2_000_000, 2))
    fast, slow = Reader(big), Reader(big)
    same = solve(fast, 40) == brute_force(slow, 40)
    print(f"target 40 in a 10^6 array: agrees with brute force: {same}, reads {fast.reads} vs {slow.reads}")
    near, whole = Reader(big), Reader(big)
    solve(near, 40); length_first(whole, 40)
    print(f"galloping to the target beats finding the length first: {near.reads < whole.reads}")
    print(f"minimal version: {minimal(Reader(big), 1_999_998)}")


if __name__ == "__main__":
    main()
