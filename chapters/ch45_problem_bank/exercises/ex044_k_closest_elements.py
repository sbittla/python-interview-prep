"""
Exercise 044 — The k Values Closest to x                     [Tier: ★ Core]
Chapter 45 · Binary search · Intermediate · Pattern: Binary search for a window's left edge · Target time: 25 min

Problem
-------
Given a sorted list `arr`, an integer k (1 <= k <= len(arr)) and a value x, return the
k elements closest to x, in ascending order. Value a is closer than b if |a - x| <
|b - x|, or the distances are equal and a < b. (Resembles the well-known "Find K
Closest Elements" problem.)

Examples
--------
>>> solve([1, 2, 3, 4, 5], 4, 3)
[1, 2, 3, 4]
>>> solve([1, 2, 3, 4, 5], 4, -1)
[1, 2, 3, 4]
>>> solve([1, 1, 2, 2, 2, 2, 2, 3, 3], 3, 3)
[2, 3, 3]

Constraints
-----------
- 1 <= k <= len(arr) <= 10^4, arr sorted non-decreasing
- -10^4 <= arr[i], x <= 10^4

Hidden edge cases
-----------------
- x below arr[0] or above arr[-1]: the first or last k values.
- Ties: equal distance prefers the smaller value (the left one).
- Duplicates, including duplicates exactly at x.
- k == len(arr): the whole list.

Hints
-----
1. The answer is always a contiguous window arr[i:i + k].
2. Compare the two candidates that a window starting at mid would trade: arr[mid] (it
   would keep) and arr[mid + k] (it would exclude). If x - arr[mid] > arr[mid + k] - x,
   the window must start later.

Follow-ups
----------
- Unsorted input: a max-heap of size k by (distance, value), O(n log k).
- Stream of queries on the same array: still O(log n + k) each.

Common wrong answers
--------------------
- Comparing absolute values |x - arr[mid]| > |arr[mid + k] - x|: fails when both are on
  the same side of x with duplicates.
- Searching start in [0, n - 1] and reading arr[mid + k] out of range.
- Bisecting for x, then expanding without the tie rule (returns larger values on ties).
"""
from __future__ import annotations

from bisect import bisect_left


def brute_force(arr: list[int], k: int, x: int) -> list[int]:
    raise NotImplementedError("TODO")


def shrink_ends(arr: list[int], k: int, x: int) -> list[int]:
    raise NotImplementedError("TODO")


def solve(arr: list[int], k: int, x: int) -> list[int]:
    """Binary search the left edge of the k-window."""
    raise NotImplementedError("TODO")


# Minimal interview version (bisect's key= needs Python 3.10+)
def minimal(arr, k, x):
    raise NotImplementedError("TODO")


def main() -> None:
    for arr, k, x in (([1, 2, 3, 4, 5], 4, 3), ([1, 2, 3, 4, 5], 4, -1), ([1, 2, 3, 4, 5], 2, 99),
                      ([1, 1, 2, 2, 2, 2, 2, 3, 3], 3, 3), ([1, 3], 1, 2), ([0, 0, 1, 2, 3, 3, 4, 7, 7, 8], 3, 5),
                      ([4], 1, 4)):
        print(f"k={k} closest to {x} in {arr}: {solve(arr, k, x)}")
    sample = [-5, -2, -2, 0, 3, 3, 3, 8, 11, 12]
    ok = all(brute_force(sample, k, x) == solve(sample, k, x) for k in range(1, 11) for x in range(-8, 15))
    print(f"brute force agrees: {ok}")
    ok = all(shrink_ends(sample, k, x) == solve(sample, k, x) for k in range(1, 11) for x in range(-8, 15))
    print(f"shrink-from-ends agrees: {ok}")
    print(f"minimal version: {minimal(sample, 4, 4)}")


if __name__ == "__main__":
    main()
