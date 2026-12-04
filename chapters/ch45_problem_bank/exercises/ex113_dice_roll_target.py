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
    raise NotImplementedError("TODO")


def memoised(n: int, k: int, target: int) -> int:
    raise NotImplementedError("TODO")


def tabulated(n: int, k: int, target: int) -> int:
    """dp[d][t] = ways for d dice to total t."""
    raise NotImplementedError("TODO")


def solve(n: int, k: int, target: int) -> int:
    """One row; each new row is a sliding-window sum of the old one."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(n, k, target):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [(1, 6, 3), (2, 6, 7), (2, 5, 10), (3, 2, 7), (1, 1, 1), (4, 1, 3), (30, 30, 500), (30, 30, 1000)]
    for n, k, target in cases:
        print(f"{n:2} dice x {k:2} faces, target {target:4} -> {solve(n, k, target)}")
    print(f"brute force agrees on small cases: {all(brute_force(*c) == solve(*c) for c in cases[:6])}")
    print(f"memoised/tabulated/minimal agree: "
          f"{all(memoised(*c) == tabulated(*c) == minimal(*c) == solve(*c) for c in cases)}")


if __name__ == "__main__":
    main()
