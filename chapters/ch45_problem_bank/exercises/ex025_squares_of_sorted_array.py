"""
Exercise 025 — Squares of a Sorted Array                    [Tier: ★ Core]
Chapter 45 · Two pointers · Beginner · Pattern: Opposite-end pointers, fill from the back · Target time: 10 min

Problem
-------
You are given a list of integers sorted in non-decreasing order; some may be negative.
Return a new list holding the square of every element, also sorted in non-decreasing
order. Aim for a single linear pass. (Resembles the well-known "Squares of a Sorted
Array" problem.)

Examples
--------
>>> solve([-4, -1, 0, 3, 10])
[0, 1, 9, 16, 100]
>>> solve([-7, -3, 2, 3, 11])
[4, 9, 9, 49, 121]
>>> solve([])
[]

Constraints
-----------
- 0 <= len(nums) <= 10^5
- -10^4 <= nums[i] <= 10^4, sorted non-decreasing.

Hidden edge cases
-----------------
- All negatives: the output is the input reversed and squared.
- All non-negatives: squaring keeps the order.
- Equal magnitudes on both sides (-3 and 3) must both appear.
- Empty input returns an empty list.

Hints
-----
1. The largest square is always at one of the two ends of the input. Why?
2. Fill the answer from the last slot backwards.

Follow-ups
----------
- Apply any convex function f(x) = a*x^2 + b*x + c with a > 0 (the extremes are still at
  the ends; for a < 0 fill from the front instead).
- Return the number of distinct squares without building the list.

Common wrong answers
--------------------
- Filling from the front: the smallest square sits somewhere in the middle, not at an end.
- Comparing nums[lo] < nums[hi] instead of their absolute values.
- Using `while lo < hi`, which drops the last remaining element.
"""
from __future__ import annotations


def brute_force(nums: list[int]) -> list[int]:
    """Square, then sort: O(n log n)."""
    raise NotImplementedError("TODO")


def split_and_merge(nums: list[int]) -> list[int]:
    """Find the first non-negative value, then merge the two sorted runs outward."""
    raise NotImplementedError("TODO")


def solve(nums: list[int]) -> list[int]:
    """Two pointers at the ends; place the larger square in the last free slot."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(nums):
    raise NotImplementedError("TODO")


def main() -> None:
    for nums in ([-4, -1, 0, 3, 10], [-7, -3, 2, 3, 11], [-5, -3, -1], [0, 2, 4], [-3, 3], [7], []):
        print(f"squares {nums} -> {solve(nums)}")
    sample = [-9, -2, -2, 0, 1, 5]
    print(f"brute force agrees: {brute_force(sample) == solve(sample)}")
    print(f"split-and-merge agrees: {split_and_merge(sample) == solve(sample)}")
    print(f"minimal version: {minimal(sample)}")


if __name__ == "__main__":
    main()
