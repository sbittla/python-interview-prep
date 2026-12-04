"""
Exercise 035 — Longest Run of Ones With k Flips              [Tier: ★ Core]
Chapter 45 · Sliding window · Intermediate · Pattern: Variable window with a budget · Target time: 20 min

Problem
-------
Given a list of 0s and 1s and an integer k >= 0, you may turn at most k zeros into
ones. Return the length of the longest contiguous block of ones you can produce.
(Resembles the well-known "Max Consecutive Ones III" problem.)

Examples
--------
>>> solve([1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], 2)
6
>>> solve([0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], 3)
10
>>> solve([0, 0, 0], 0)
0

Constraints
-----------
- 0 <= len(bits) <= 10^5, bits[i] in {0, 1}
- 0 <= k <= len(bits)

Hidden edge cases
-----------------
- k == 0: the answer is the longest existing run of ones.
- k >= number of zeros: the whole list.
- All zeros: min(k, n).
- Empty list: 0.

Hints
-----
1. Rephrase: find the longest window containing at most k zeros.
2. Grow the right edge; when the window holds k + 1 zeros, move the left edge until it
   holds k again.

Follow-ups
----------
- Return the positions to flip.
- Stream version: bits arrive one at a time and k is small — keep a deque of the last
  k + 1 zero positions.
- "Non-shrinking window" trick: move left by at most one per step; the window size never
  decreases, so the final size is the answer.

Common wrong answers
--------------------
- Using `if` instead of `while` when shrinking (only correct with the non-shrinking
  trick, and then you must not read the window size as "current valid length").
- Counting ones instead of zeros against the budget.
- Resetting the window to empty at each excess zero, which loses overlapping windows.
"""
from __future__ import annotations

from bisect import bisect_left


def brute_force(bits: list[int], k: int) -> int:
    raise NotImplementedError("TODO")


def prefix_bisect(bits: list[int], k: int) -> int:
    """pre[i] = zeros in bits[:i] is non-decreasing: bisect for the leftmost valid start."""
    raise NotImplementedError("TODO")


def solve(bits: list[int], k: int) -> int:
    """Longest window holding at most k zeros."""
    raise NotImplementedError("TODO")


# Minimal interview version (non-shrinking window)
def minimal(bits, k):
    raise NotImplementedError("TODO")


def main() -> None:
    for bits, k in (([1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], 2),
                    ([0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], 3),
                    ([0, 0, 0], 0), ([0, 0, 0], 2), ([1, 0, 1], 0), ([1, 0, 1], 5), ([], 1)):
        print(f"k={k} bits={bits} -> {solve(bits, k)}")
    sample = [1, 0, 0, 1, 1, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1]
    print(f"brute force agrees: {all(brute_force(sample, k) == solve(sample, k) for k in range(5))}")
    print(f"prefix+bisect agrees: {all(prefix_bisect(sample, k) == solve(sample, k) for k in range(5))}")
    print(f"minimal (non-shrinking) version: {minimal(sample, 2)}")


if __name__ == "__main__":
    main()
