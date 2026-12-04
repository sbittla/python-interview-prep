"""
Exercise 110 — Count Sign Choices That Reach a Target          [Tier: ★ Core]
Chapter 45 · Dynamic programming · Intermediate · Pattern: Subset-count DP after an algebraic transform · Target time: 25 min

Problem
-------
Put a + or - sign in front of every number in a list of non-negative integers. Count how
many of the 2^n sign patterns make the signed sum equal to target. Two patterns differ if
any position has a different sign, even if the numbers are equal (so a 0 doubles the
count). (Resembles the well-known "Target Sum" problem.)

Examples
--------
>>> solve([1, 1, 1, 1, 1], 3)
5
>>> solve([1], 1)
1
>>> solve([0, 0, 1], 1)
4

Constraints
-----------
- 1 <= len(nums) <= 20; 0 <= nums[i] <= 1000; sum(nums) <= 1000; |target| <= 1000.

Hidden edge cases
-----------------
- Zeros: +0 and -0 are different patterns; each zero doubles the count.
- |target| > sum(nums): answer 0 (and a negative array index if you are careless).
- (sum + target) odd: answer 0.

Hints
-----
1. Let P be the sum of the plus-signed numbers. Then P - (S - P) = target, so
   P = (S + target) / 2.
2. Now count subsets with sum P — a counting knapsack.
3. Iterate the sum downwards in a 1D table so each number is used once.

Follow-ups
----------
- Return the minimum |signed sum| achievable (subset sum closest to S/2).
- Allow each number to be +, - or skipped (three-way choice; use a dict of sums).
- Numbers can be negative: the transform still works, but use a dict instead of an array.

Common wrong answers
--------------------
- Treating zeros like positive numbers in a "subset sum > 0" loop and missing the doubling.
- Not checking parity or |target| <= S before indexing.
- Iterating p upwards (counts unbounded multisets).
"""
from __future__ import annotations

from collections import Counter
from functools import lru_cache


def brute_force(nums: list[int], target: int) -> int:
    """Try both signs for every number."""
    raise NotImplementedError("TODO")


def memoised(nums: list[int], target: int) -> int:
    """Cache ways(i, running sum)."""
    raise NotImplementedError("TODO")


def _plus_sum(nums: list[int], target: int) -> int | None:
    raise NotImplementedError("TODO")


def tabulated(nums: list[int], target: int) -> int:
    """dp[i][p] = subsets of nums[:i] with sum p."""
    raise NotImplementedError("TODO")


def solve(nums: list[int], target: int) -> int:
    """One row, p descending."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(nums, target):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [([1, 1, 1, 1, 1], 3), ([1], 1), ([0, 0, 1], 1), ([1, 2, 3], 7), ([1, 2, 3], -6),
             ([2, 3], 0), ([0] * 5, 0), ([50] * 20, 0)]
    for nums, target in cases:
        print(f"{nums} target {target} -> {solve(nums, target)}")
    print(f"all rungs agree: "
          f"{all(brute_force(n, t) == memoised(n, t) == tabulated(n, t) == minimal(n, t) == solve(n, t) for n, t in cases)}")


if __name__ == "__main__":
    main()
