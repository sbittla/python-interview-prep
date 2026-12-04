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

Approach ladder
---------------
1. Brute force — recurse choosing + or - for each number. O(2^n) time, O(n) depth.
2. Memoised — cache ways(i, running_sum); running sums lie in [-S, S]. O(n * S) time and
   space.
3. Tabulated — after the transform, dp[i][p] = subsets of the first i numbers summing to
   p. O(n * P) time and space.
4. Space-optimised — one row, p descending. O(n * P) time, O(P) space. We move up because
   the transform halves the range and the 1D row needs only the previous row.

Complexity
----------
Optimal: O(n * P) time, O(P) space with P = (S + target) / 2 <= S.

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

    def go(i: int, total: int) -> int:
        if i == len(nums):
            return int(total == target)
        return go(i + 1, total + nums[i]) + go(i + 1, total - nums[i])

    return go(0, 0)


def memoised(nums: list[int], target: int) -> int:
    """Cache ways(i, running sum)."""

    @lru_cache(maxsize=None)
    def ways(i: int, total: int) -> int:
        if i == len(nums):
            return int(total == target)
        return ways(i + 1, total + nums[i]) + ways(i + 1, total - nums[i])

    return ways(0, 0)


def _plus_sum(nums: list[int], target: int) -> int | None:
    s = sum(nums)
    if abs(target) > s or (s + target) % 2:
        return None
    return (s + target) // 2


def tabulated(nums: list[int], target: int) -> int:
    """dp[i][p] = subsets of nums[:i] with sum p."""
    p_target = _plus_sum(nums, target)
    if p_target is None:
        return 0
    n = len(nums)
    dp = [[0] * (p_target + 1) for _ in range(n + 1)]
    dp[0][0] = 1
    for i in range(1, n + 1):
        x = nums[i - 1]
        for p in range(p_target + 1):
            dp[i][p] = dp[i - 1][p] + (dp[i - 1][p - x] if p >= x else 0)
    return dp[n][p_target]


def solve(nums: list[int], target: int) -> int:
    """One row, p descending."""
    p_target = _plus_sum(nums, target)
    if p_target is None:
        return 0
    dp = [1] + [0] * p_target
    for x in nums:
        for p in range(p_target, x - 1, -1):
            dp[p] += dp[p - x]
    return dp[p_target]


# Minimal interview version
def minimal(nums, target):
    ways = Counter({0: 1})
    for x in nums:
        nxt = Counter()
        for s, c in ways.items():
            nxt[s + x] += c
            nxt[s - x] += c
        ways = nxt
    return ways[target]


def main() -> None:
    cases = [([1, 1, 1, 1, 1], 3), ([1], 1), ([0, 0, 1], 1), ([1, 2, 3], 7), ([1, 2, 3], -6),
             ([2, 3], 0), ([0] * 5, 0), ([50] * 20, 0)]
    for nums, target in cases:
        print(f"{nums} target {target} -> {solve(nums, target)}")
    print(f"all rungs agree: "
          f"{all(brute_force(n, t) == memoised(n, t) == tabulated(n, t) == minimal(n, t) == solve(n, t) for n, t in cases)}")


if __name__ == "__main__":
    main()
