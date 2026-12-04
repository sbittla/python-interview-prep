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

Approach ladder
---------------
1. Brute force — try all 2^n subsets (include/exclude recursion). O(2^n) time, O(n) depth.
2. Memoised — cache can(i, t) for i <= n, t <= S/2. O(n * S) time and space, O(n) depth.
3. Tabulated — 2D boolean table dp[i][t]. O(n * S) time, O(n * S) space.
4. Space-optimised — one row, t looping from S/2 down to x. O(n * S) time, O(S) space.
   (Bonus: a Python int as a bitset, reach |= reach << x, does the same row update in
   one big-int shift — the fastest version in CPython.) We move up because each row needs
   only the previous row.

Complexity
----------
Optimal: O(n * S) time (O(n * S / 64) word operations with the bitset), O(S) space.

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
    total = sum(nums)
    if total % 2:
        return False
    half = total // 2

    def go(i: int, t: int) -> bool:
        if t == 0:
            return True
        if i == len(nums) or t < 0:
            return False
        return go(i + 1, t - nums[i]) or go(i + 1, t)

    return go(0, half)


def memoised(nums: list[int]) -> bool:
    """can(i, t): can nums[i:] make t?"""
    total = sum(nums)
    if total % 2:
        return False

    @lru_cache(maxsize=None)
    def can(i: int, t: int) -> bool:
        if t == 0:
            return True
        if i == len(nums) or t < 0:
            return False
        return can(i + 1, t - nums[i]) or can(i + 1, t)

    return can(0, total // 2)


def tabulated(nums: list[int]) -> bool:
    """dp[i][t]: can the first i numbers make t?"""
    total = sum(nums)
    if total % 2:
        return False
    half = total // 2
    n = len(nums)
    dp = [[False] * (half + 1) for _ in range(n + 1)]
    dp[0][0] = True
    for i in range(1, n + 1):
        x = nums[i - 1]
        for t in range(half + 1):
            dp[i][t] = dp[i - 1][t] or (t >= x and dp[i - 1][t - x])
    return dp[n][half]


def space_optimised(nums: list[int]) -> bool:
    """One boolean row, t descending."""
    total = sum(nums)
    if total % 2:
        return False
    half = total // 2
    reach = [True] + [False] * half
    for x in nums:
        for t in range(half, x - 1, -1):
            if reach[t - x]:
                reach[t] = True
        if reach[half]:
            return True
    return reach[half]


def solve(nums: list[int]) -> bool:
    """Big-int bitset: bit t set <=> sum t reachable."""
    total = sum(nums)
    if total % 2:
        return False
    half = total // 2
    reach = 1
    for x in nums:
        reach |= reach << x
    return bool(reach >> half & 1)


# Minimal interview version
def minimal(nums):
    s = sum(nums)
    if s % 2:
        return False
    dp = {0}
    for x in nums:
        dp |= {v + x for v in dp}
    return s // 2 in dp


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
