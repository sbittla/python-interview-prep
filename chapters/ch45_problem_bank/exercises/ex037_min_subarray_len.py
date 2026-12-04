"""
Exercise 037 — Shortest Run Reaching a Target Sum            [Tier: ★ Core]
Chapter 45 · Sliding window · Intermediate · Pattern: Shrinking window (shortest valid) · Target time: 15 min

Problem
-------
Given a list of POSITIVE integers and a positive integer `target`, return the length of
the shortest contiguous slice whose sum is at least `target`, or 0 if no slice reaches
it. (Resembles the well-known "Minimum Size Subarray Sum" problem.)

Examples
--------
>>> solve(7, [2, 3, 1, 2, 4, 3])
2
>>> solve(4, [1, 4, 4])
1
>>> solve(11, [1, 1, 1, 1, 1])
0

Constraints
-----------
- 0 <= len(nums) <= 10^5, 1 <= nums[i] <= 10^4
- 1 <= target <= 10^9

Hidden edge cases
-----------------
- No slice reaches the target (total sum too small): 0, not len(nums) or infinity.
- A single element already reaches the target: 1.
- Only the whole list works: len(nums).
- Empty list: 0.

Hints
-----
1. Positivity is the key: extending a window only increases its sum, shrinking only
   decreases it.
2. Each time the window is valid, record its length and shrink from the left.

Follow-ups
----------
- Negative numbers allowed: the window breaks; see exercise 040 (monotonic deque).
- Count slices with sum >= target (for each right end, add left).

Common wrong answers
--------------------
- Using `if` instead of `while` when shrinking: misses shorter windows.
- Returning the sentinel (n + 1 or inf) when nothing is found.
- Applying the window to inputs with zeros or negatives without re-checking the argument.
"""
from __future__ import annotations

from bisect import bisect_left


def brute_force(target: int, nums: list[int]) -> int:
    raise NotImplementedError("TODO")


def prefix_bisect(target: int, nums: list[int]) -> int:
    raise NotImplementedError("TODO")


def solve(target: int, nums: list[int]) -> int:
    """Shrinking window over positive numbers."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(target, nums):
    raise NotImplementedError("TODO")


def main() -> None:
    for target, nums in ((7, [2, 3, 1, 2, 4, 3]), (4, [1, 4, 4]), (11, [1, 1, 1, 1, 1]),
                         (15, [1, 2, 3, 4, 5]), (3, [5]), (1, [])):
        print(f"target={target} nums={nums} -> {solve(target, nums)}")
    sample = [4, 1, 1, 3, 2, 7, 1, 1, 5]
    print(f"brute force agrees: {all(brute_force(t, sample) == solve(t, sample) for t in range(1, 30))}")
    print(f"prefix+bisect agrees: {all(prefix_bisect(t, sample) == solve(t, sample) for t in range(1, 30))}")
    print(f"minimal version: {minimal(9, sample)}")


if __name__ == "__main__":
    main()
