"""
Exercise 02 — Subsets with duplicates              [Tier: ★ Core]
Chapter 18 · Pattern: backtracking + sort-and-skip dedup · Target time: 12 min

Problem
-------
The input list may contain repeated values. Return every distinct subset (as a multiset) exactly
once. Each subset is returned in non-decreasing order; the order of subsets does not matter.

Examples
--------
>>> sorted(solve([1, 2, 2]))
[[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]

Constraints
-----------
- 0 <= len(nums) <= 12
- Values may repeat.

Hints
-----
- Sort first so equal values sit next to each other.
- At one level of the recursion, picking the first 2 or the second 2 leads to identical subtrees.
- Skip nums[i] when i > start and nums[i] == nums[i - 1].

Your task
---------
Implement `brute_force` (all subsets + set of sorted tuples), `solve` (sort and skip).

Follow-ups
----------
- Why is the condition `i > start` and not `i > 0`? (Using the same value deeper is allowed.)
- Count distinct subsets without listing them: product of (count + 1) over distinct values.
"""
from __future__ import annotations


def brute_force(nums: list[int]) -> list[list[int]]:
    raise NotImplementedError("TODO")


def solve(nums: list[int]) -> list[list[int]]:
    raise NotImplementedError("TODO")


def main() -> None:
    print("solve([1, 2, 2])       =", solve([1, 2, 2]))
    print("brute_force([1, 2, 2]) =", brute_force([1, 2, 2]))
    print("agree                  :", sorted(solve([1, 2, 2])) == brute_force([1, 2, 2]))
    print("solve([2, 2, 2])       =", solve([2, 2, 2]))
    print("solve([4, 4, 1, 4])    =", solve([4, 4, 1, 4]))
    many = [1, 1, 2, 2, 3, 3, 3]
    print("distinct subsets of", many, "=", len(solve(many)), "(expected 3*3*4 = 36)")


if __name__ == "__main__":
    main()
