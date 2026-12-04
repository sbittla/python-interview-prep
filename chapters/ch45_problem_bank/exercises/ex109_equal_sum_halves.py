"""
Exercise 109 — Split a List Into Two Equal-Sum Halves          [Tier: ★ Core]
Chapter 45 · Dynamic programming · Intermediate · Pattern: Subset-sum (0/1 knapsack, boolean) · Target time: 20 min

Problem
-------
Given a list of positive integers, decide whether it can be divided into two groups
(every number in exactly one group) whose sums are equal. (Resembles the well-known
"Partition Equal Subset Sum" problem.) See also: Chapter 19 ex04 (0/1 knapsack) — here
the value is a yes/no "reachable" flag, which unlocks a bitset trick; and exercise 104
for k groups.

Examples
--------
>>> solve([1, 5, 11, 5])
True
>>> solve([1, 2, 3, 5])
False
>>> solve([2, 2])
True

Constraints
-----------
- 1 <= len(nums) <= 200; 1 <= nums[i] <= 100 (so the total is at most 20000).

Hidden edge cases
-----------------
- Odd total: False at once.
- A single (positive) number is always False: the other group would sum to 0.
- One number larger than half the total: False.

Hints
-----
1. You need a subset summing to exactly total / 2.
2. can(i, t): can the first i numbers make t? Either skip nums[i-1] or take it.
3. In a 1D table, loop t downwards so each number is used at most once.

Follow-ups
----------
- Minimise the difference between the two sums (last reachable t <= S/2).
- Return the actual subset (keep the 2D table or parent pointers).
- Negative numbers: shift by the negative total or use a set of reachable sums.

Common wrong answers
--------------------
- Looping t upwards in the 1D table (reuses a number many times: unbounded knapsack).
- Sorting descending and greedily filling half — on [3, 3, 2, 2, 2, 2] it takes 3+3 = 6,
  cannot add a 2 without passing 7, and says False (3+2+2 twice works).
- Forgetting the odd-total check, then integer-dividing and answering the wrong question.
"""
from __future__ import annotations

from functools import lru_cache


def brute_force(nums: list[int]) -> bool:
    """Include/exclude recursion over all subsets."""
    raise NotImplementedError("TODO")


def memoised(nums: list[int]) -> bool:
    """can(i, t): can nums[i:] make t?"""
    raise NotImplementedError("TODO")


def tabulated(nums: list[int]) -> bool:
    """dp[i][t]: can the first i numbers make t?"""
    raise NotImplementedError("TODO")


def space_optimised(nums: list[int]) -> bool:
    """One boolean row, t descending."""
    raise NotImplementedError("TODO")


def solve(nums: list[int]) -> bool:
    """Big-int bitset: bit t set <=> sum t reachable."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(nums):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [[1, 5, 11, 5], [1, 2, 3, 5], [2, 2], [7], [3, 3, 2, 2, 2], [3, 3, 2, 2, 2, 2], [100] * 198 + [99, 101], [1] * 199, [1] * 197 + [2, 2, 3]]
    for nums in cases:
        shown = nums if len(nums) <= 6 else f"<{len(nums)} numbers, sum {sum(nums)}>"
        print(f"{shown} -> {solve(nums)}")
    print(f"all rungs agree on the small cases: "
          f"{all(brute_force(c) == memoised(c) == tabulated(c) == space_optimised(c) == minimal(c) == solve(c) for c in cases[:6])}")
    print(f"space_optimised agrees on the big cases: {all(space_optimised(c) == solve(c) for c in cases[6:])}")


if __name__ == "__main__":
    main()
