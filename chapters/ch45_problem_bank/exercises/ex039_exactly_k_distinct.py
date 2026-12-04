"""
Exercise 039 — Count Subarrays With Exactly k Distinct Values  [Tier: ◆ Extended]
Chapter 45 · Sliding window · Advanced · Pattern: exactly(k) = atMost(k) - atMost(k-1) · Target time: 30 min

Problem
-------
Given a list of integers and an integer k >= 1, count the contiguous non-empty slices
that contain exactly k distinct values. (Resembles the well-known "Subarrays with K
Different Integers" problem.)

Examples
--------
>>> solve([1, 2, 1, 2, 3], 2)
7
>>> solve([1, 2, 1, 3, 4], 3)
3
>>> solve([5, 5, 5], 1)
6

Constraints
-----------
- 0 <= len(nums) <= 2 * 10^4
- 1 <= k <= len(nums) + 1 (k may exceed the number of distinct values)

Hidden edge cases
-----------------
- k larger than the number of distinct values: 0.
- All values equal and k == 1: n * (n + 1) / 2.
- Empty list: 0.
- The answer can be about n^2 / 2 — fine for Python ints.

Hints
-----
1. "Exactly k" is not monotone, so a single window cannot count it directly. "At most k"
   is monotone.
2. For a window [left, right] with at most k kinds, every slice ending at right and
   starting in [left, right] also has at most k kinds: that is right - left + 1 slices.

Follow-ups
----------
- Exactly k ODD numbers (same trick with an odd counter, or prefix counts).
- Slices with sum exactly S over 0/1 values (atMost(S) - atMost(S - 1)).

Common wrong answers
--------------------
- Running one window and adding 1 whenever len(counts) == k: misses the many shorter
  slices that also end at `right`.
- Computing at_most(k) - at_most(k) or forgetting that at_most(0) is 0.
- Not deleting keys whose count drops to zero.
"""
from __future__ import annotations

from collections import Counter


def brute_force(nums: list[int], k: int) -> int:
    raise NotImplementedError("TODO")


def at_most(nums: list[int], k: int) -> int:
    """Number of slices with at most k distinct values."""
    raise NotImplementedError("TODO")


def solve(nums: list[int], k: int) -> int:
    raise NotImplementedError("TODO")


def one_pass(nums: list[int], k: int) -> int:
    """Two left edges: `far` (window has <= k kinds) and `near` (window has <= k-1 kinds)."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(nums, k):
    raise NotImplementedError("TODO")


def main() -> None:
    for nums, k in (([1, 2, 1, 2, 3], 2), ([1, 2, 1, 3, 4], 3), ([5, 5, 5], 1),
                    ([1, 2], 3), ([], 1), ([1, 2, 3], 3)):
        print(f"exactly {k} distinct in {nums}: {solve(nums, k)}")
    sample = [2, 1, 2, 3, 1, 1, 4, 2, 2, 3]
    print(f"brute force agrees: {all(brute_force(sample, k) == solve(sample, k) for k in range(1, 6))}")
    print(f"one-pass agrees: {all(one_pass(sample, k) == solve(sample, k) for k in range(1, 6))}")
    print(f"minimal version: {minimal(sample, 2)}")


if __name__ == "__main__":
    main()
