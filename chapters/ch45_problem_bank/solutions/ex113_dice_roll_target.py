"""
Exercise 113 — Ways for n Dice to Total a Target               [Tier: ◆ Extended]
Chapter 45 · Dynamic programming · Intermediate · Pattern: Counting DP with a sliding-window sum · Target time: 25 min

Problem
-------
You roll n dice, each with faces numbered 1..k. Count the ordered outcomes (die 1's
value, die 2's value, ...) whose values add up to target. The count can be huge, so
return it modulo 1_000_000_007. (Resembles the well-known "Number of Dice Rolls With
Target Sum" problem.)

Examples
--------
>>> solve(1, 6, 3)
1
>>> solve(2, 6, 7)
6
>>> solve(30, 30, 500)
222616187

Constraints
-----------
- 1 <= n, k <= 30; 1 <= target <= 1000.

Hidden edge cases
-----------------
- target < n or target > n * k: 0 ways (skip the work).
- k = 1: exactly one outcome, valid only when target == n.
- Apply the modulus at every addition (in other languages the sums overflow; in Python
  they just get slow).

Hints
-----
1. ways(d, t) = sum of ways(d - 1, t - f) for faces f = 1..k.
2. Each row is a sliding-window sum of the previous row: keep a running window total.
3. Only the previous row is needed.

Approach ladder
---------------
1. Brute force — recurse over each die's face. O(k^n) time, O(n) depth.
2. Memoised — cache ways(d, t). O(n * target * k) time, O(n * target) space.
3. Tabulated — dp[d][t] filled row by row. O(n * target * k) time, O(n * target) space.
4. Space-optimised — one row, and each new row computed with a prefix/sliding-window sum
   so the inner k-loop disappears. O(n * target) time, O(target) space. We move up because
   the inner sum over k faces overlaps almost entirely between neighbouring t.

Complexity
----------
Optimal: O(n * target) time, O(target) space.

Follow-ups
----------
- Probability instead of count: divide by k^n (use fractions for exactness).
- Dice with different face counts (one row per die, same window trick with its own k).
- Count outcomes where no two adjacent dice show the same face (add a "last face" state).

Common wrong answers
--------------------
- Counting unordered multisets (the problem counts ordered outcomes).
- Forgetting the modulus or applying it only at the end (slow and, elsewhere, overflowing).
- Off-by-one in the window: faces are 1..k, so the window for t is t-k .. t-1.
"""
from __future__ import annotations

from functools import lru_cache

MOD = 1_000_000_007


def brute_force(n: int, k: int, target: int) -> int:
    """Try every face for every die (tiny inputs only)."""

    def go(d: int, t: int) -> int:
        if d == 0:
            return int(t == 0)
        return sum(go(d - 1, t - f) for f in range(1, k + 1) if f <= t)

    return go(n, target) % MOD


def memoised(n: int, k: int, target: int) -> int:
    @lru_cache(maxsize=None)
    def ways(d: int, t: int) -> int:
        if d == 0:
            return int(t == 0)
        if t < d or t > d * k:
            return 0
        return sum(ways(d - 1, t - f) for f in range(1, min(k, t) + 1)) % MOD

    return ways(n, target)


def tabulated(n: int, k: int, target: int) -> int:
    """dp[d][t] = ways for d dice to total t."""
    dp = [[0] * (target + 1) for _ in range(n + 1)]
    dp[0][0] = 1
    for d in range(1, n + 1):
        for t in range(1, target + 1):
            dp[d][t] = sum(dp[d - 1][t - f] for f in range(1, min(k, t) + 1)) % MOD
    return dp[n][target]


def solve(n: int, k: int, target: int) -> int:
    """One row; each new row is a sliding-window sum of the old one."""
    if target < n or target > n * k:
        return 0
    row = [1] + [0] * target
    for _ in range(n):
        new = [0] * (target + 1)
        window = 0  # sum of row[t-k .. t-1]
        for t in range(1, target + 1):
            window += row[t - 1]
            if t - k - 1 >= 0:
                window -= row[t - k - 1]
            new[t] = window % MOD
        row = new
    return row[target]


# Minimal interview version
def minimal(n, k, target):
    dp = [1] + [0] * target
    for _ in range(n):
        dp = [0] + [sum(dp[max(0, t - k):t]) % MOD for t in range(1, target + 1)]
    return dp[target]


def main() -> None:
    cases = [(1, 6, 3), (2, 6, 7), (2, 5, 10), (3, 2, 7), (1, 1, 1), (4, 1, 3), (30, 30, 500), (30, 30, 1000)]
    for n, k, target in cases:
        print(f"{n:2} dice x {k:2} faces, target {target:4} -> {solve(n, k, target)}")
    print(f"brute force agrees on small cases: {all(brute_force(*c) == solve(*c) for c in cases[:6])}")
    print(f"memoised/tabulated/minimal agree: "
          f"{all(memoised(*c) == tabulated(*c) == minimal(*c) == solve(*c) for c in cases)}")


if __name__ == "__main__":
    main()
