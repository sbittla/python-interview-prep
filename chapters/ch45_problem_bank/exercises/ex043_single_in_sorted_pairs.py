"""
Exercise 043 — The Unpaired Element in a Sorted List         [Tier: ★ Core]
Chapter 45 · Binary search · Intermediate · Pattern: Binary search on index parity · Target time: 20 min

Problem
-------
A sorted list contains every value exactly twice, except one value that appears once.
Return that value in O(log n) time and O(1) space. (Resembles the well-known "Single
Element in a Sorted Array" problem.)

Examples
--------
>>> solve([1, 1, 2, 3, 3, 4, 4, 8, 8])
2
>>> solve([3, 3, 7, 7, 10, 11, 11])
10
>>> solve([5])
5

Constraints
-----------
- len(nums) is odd, 1 <= len(nums) <= 10^5
- nums is sorted non-decreasing; values may be negative.

Hidden edge cases
-----------------
- The single value is first or last.
- A list of length 1.
- Negative values and zero (rules out tricks that assume positive values).

Hints
-----
1. Before the single element, pairs start at EVEN indices; after it, at ODD indices.
2. Look at an even mid: if nums[mid] == nums[mid + 1], the single is to the right.

Follow-ups
----------
- Unsorted list: only XOR works, O(n).
- Every value appears three times except one: bit counting mod 3 (unsorted), or the
  same parity idea with groups of three (sorted).

Common wrong answers
--------------------
- Using odd mids without adjusting, which flips the parity rule.
- `hi = len(nums)` with an even-mid rule that reads nums[mid + 1] out of range.
- Comparing nums[mid] with nums[mid - 1] and nums[mid + 1] without guarding the ends.
"""
from __future__ import annotations

from functools import reduce
from operator import xor


def brute_force(nums: list[int]) -> int:
    raise NotImplementedError("TODO")


def pair_walk(nums: list[int]) -> int:
    raise NotImplementedError("TODO")


def solve(nums: list[int]) -> int:
    """Binary search over even indices for the first broken pair."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(nums):
    raise NotImplementedError("TODO")


def main() -> None:
    for nums in ([1, 1, 2, 3, 3, 4, 4, 8, 8], [3, 3, 7, 7, 10, 11, 11], [5], [0, 1, 1],
                 [-4, -4, -1, -1, 6], [2, 2, 9]):
        print(f"single in {nums}: {solve(nums)}")
    sample = [-3, -3, 0, 0, 1, 1, 4, 6, 6, 9, 9]
    print(f"brute force (xor) agrees: {brute_force(sample) == solve(sample)}")
    print(f"pair walk agrees: {pair_walk(sample) == solve(sample)}")
    print(f"minimal version (mid ^ 1 trick): {minimal(sample)}")


if __name__ == "__main__":
    main()
