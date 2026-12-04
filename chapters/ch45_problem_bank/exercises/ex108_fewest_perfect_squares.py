"""
Exercise 108 — Fewest Perfect Squares That Sum to n           [Tier: ★ Core]
Chapter 45 · Dynamic programming · Intermediate · Pattern: Unbounded min-count DP (then a number-theory shortcut) · Target time: 25 min

Problem
-------
Return the smallest number of perfect squares (1, 4, 9, 16, ...) whose sum is exactly n.
Squares may repeat. (Resembles the well-known "Perfect Squares" problem.)
See also: Chapter 19 ex04 (minimum coins) — this is coin change where the coins are squares.

Examples
--------
>>> solve(12)
3
>>> solve(13)
2
>>> solve(7)
4

Constraints
-----------
- 0 <= n <= 10^4 for the DP rungs; the optimal rung handles n up to 10^12.

Hidden edge cases
-----------------
- n = 0 needs zero squares.
- Perfect squares answer 1 — including 1 itself.
- n = 7, 15, 28, ...: numbers of the form 4^a(8b+7) are the only ones that need 4.

Hints
-----
1. best(n) = 1 + min over squares s <= n of best(n - s).
2. Compute best for 0..n in increasing order; each uses at most sqrt(n) earlier entries.
3. For a faster answer: the answer is always <= 4 (Lagrange). Test 1, then 2, then the 4
   condition; otherwise 3.

Follow-ups
----------
- Return one optimal decomposition (store the chosen square per dp entry).
- Use cubes instead of squares (no closed form: fall back to the DP or BFS).
- BFS over remainders gives the same answer and stops at the first level that hits 0.

Common wrong answers
--------------------
- Greedy (take the largest square first): 12 -> 9+1+1+1 = 4 squares, but 4+4+4 = 3.
- Initialising dp with 0 instead of infinity for unreachable values.
- Testing the 4-case without stripping factors of 4 first.
"""
from __future__ import annotations

from functools import lru_cache
from math import isqrt


def brute_force(n: int) -> int:
    """Plain recursion (small n only)."""
    raise NotImplementedError("TODO")


def memoised(n: int) -> int:
    """Top-down with a cache (recursion depth ~n: keep n below ~300 in CPython)."""
    raise NotImplementedError("TODO")


def tabulated(n: int) -> int:
    """dp[m] = fewest squares summing to m."""
    raise NotImplementedError("TODO")


def solve(n: int) -> int:
    """Number theory: the answer is 0..4 and each case is testable."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(n):
    raise NotImplementedError("TODO")


def main() -> None:
    for n in (0, 1, 7, 12, 13, 28, 43, 100, 9999):
        print(f"n = {n:5}: {solve(n)} squares")
    print(f"n = 10^12 + 7 (far beyond any DP): {solve(10**12 + 7)}")
    print(f"greedy on 12 would give 4 (9+1+1+1); optimal = {solve(12)}")
    print(f"brute force agrees n<=30: {all(brute_force(n) == solve(n) for n in range(31))}")
    print(f"tabulated agrees on samples: {all(tabulated(n) == solve(n) for n in (0, 1, 2, 3000, 2999, 1792))}")
    table = [0] + [10**9] * 3000
    for m in range(1, 3001):
        table[m] = 1 + min(table[m - s * s] for s in range(1, isqrt(m) + 1))
    print(f"solve matches a full table 0..3000: {all(table[m] == solve(m) for m in range(3001))}")
    print(f"memoised and minimal agree: {memoised(300) == minimal(300) == solve(300)}")


if __name__ == "__main__":
    main()
