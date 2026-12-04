"""
Exercise 065 — Best Worst-Case for Every Window Size                [Tier: ◆ Extended]
Chapter 45 · Stacks and queues · Advanced · Pattern: Monotonic stack spans + suffix maximum · Target time: 30 min

Problem
-------
For a list of n integers and each window size w = 1..n, look at every contiguous window of
length w, take the minimum of each window, and keep the largest of those minimums.
Return the n answers as a list (index 0 is for w = 1).
(Resembles the "maximum of minimums for every window size" problem.)
See also: Chapter 12 ex09 (sliding-window maximum for one fixed size) and ex07
(previous/next smaller element spans).

Examples
--------
>>> solve([10, 20, 30, 50, 10, 70, 30])
[70, 30, 20, 10, 10, 10, 10]
>>> solve([1, 2, 3])
[3, 2, 1]
>>> solve([])
[]

Constraints
-----------
- 0 <= n <= 10^5
- -10^9 <= nums[i] <= 10^9

Hidden edge cases
-----------------
- Equal values: a run of equal values spans the whole run, whichever tie rule you use.
- Some window sizes are the exact span of no element: they inherit the answer of a larger
  size (the answers never increase as w grows).
- A strictly increasing list: the answer for size w is nums[n - w].
- Single element or empty list.

Hints
-----
1. Turn the question around: for each element, what is the longest window in which it is
   the minimum? That length is (next smaller index) - (previous smaller index) - 1.
2. An element that is the minimum of a window of length L is also a candidate for every
   smaller size (any shorter window inside that span has a minimum >= it).
3. Record each element at its span length, then sweep from large w to small w taking a
   running maximum.

Follow-ups
----------
- Minimum of maximums for every window size (flip the comparisons).
- Answer only q queried sizes (the same table, then O(1) per query).
- Largest rectangle in a histogram: maximise value * span instead of tabulating spans.

Common wrong answers
--------------------
- Skipping the suffix-maximum sweep, leaving sizes that no span hits at the default value.
- Off-by-one in the span: it is next - prev - 1, not next - prev.
- Strict comparisons on both sides of a run of equal values, which shortens the span.
"""
from __future__ import annotations

from collections import deque


def brute_force(nums: list[int]) -> list[int]:
    """Every window via a running minimum. O(n^2)."""
    raise NotImplementedError("TODO")


def per_size_deque(nums: list[int]) -> list[int]:
    """Sliding-window minimum for each size separately. O(n^2)."""
    raise NotImplementedError("TODO")


def solve(nums: list[int]) -> list[int]:
    """Span of each element as the minimum, then a suffix maximum over sizes."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(nums):
    raise NotImplementedError("TODO")


def main() -> None:
    for nums in ([10, 20, 30, 50, 10, 70, 30], [1, 2, 3], [3, 2, 1], [], [5],
                 [4, 4, 4], [2, -1, 3, -1, 5]):
        print(f"{nums} -> {solve(nums)}")
    big = [(i * 7919) % 100_003 for i in range(100_000)]
    res = solve(big)
    print(f"100000 values: sizes 1..3 -> {res[:3]}, size 100000 -> {res[-1]}, "
          f"non-increasing: {all(a >= b for a, b in zip(res, res[1:]))}")
    print(f"minimal: {minimal([10, 20, 30, 50, 10, 70, 30])}")


if __name__ == "__main__":
    main()
