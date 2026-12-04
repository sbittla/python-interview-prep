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

Approach ladder
---------------
1. Brute force — plain recursion over the largest square used, no caching. Exponential
   time (about sqrt(n)^depth), O(sqrt n)-ish depth. Only n <= 40 or so.
2. Memoised — cache best(m) for every m. O(n * sqrt n) time, O(n) space plus O(n)
   recursion depth (needs care in CPython).
3. Tabulated — dp[m] for m = 0..n in order. O(n * sqrt n) time, O(n) space; no recursion.
   (No space-optimised rung: dp[m] may need any earlier entry.)
4. Optimal — Lagrange's four-square theorem plus Legendre's three-square theorem:
   1 if n is a square; 2 if n = a^2 + b^2 for some a; 4 if n = 4^a(8b+7); else 3.
   O(sqrt n) time, O(1) space. We move up because the structure of the answer is known.

Complexity
----------
Optimal: O(sqrt n) time, O(1) space. DP: O(n sqrt n) time, O(n) space.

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
    if n == 0:
        return 0
    return 1 + min(brute_force(n - s * s) for s in range(1, isqrt(n) + 1))


def memoised(n: int) -> int:
    """Top-down with a cache (recursion depth ~n: keep n below ~300 in CPython)."""

    @lru_cache(maxsize=None)
    def best(m: int) -> int:
        if m == 0:
            return 0
        result = m  # m ones always works
        for s in range(isqrt(m), 0, -1):
            result = min(result, 1 + best(m - s * s))
        return result

    return best(n)


def tabulated(n: int) -> int:
    """dp[m] = fewest squares summing to m."""
    dp = [0] + [n + 1] * n
    squares = [s * s for s in range(1, isqrt(n) + 1)]
    for m in range(1, n + 1):
        for sq in squares:
            if sq > m:
                break
            if dp[m - sq] + 1 < dp[m]:
                dp[m] = dp[m - sq] + 1
    return dp[n]


def solve(n: int) -> int:
    """Number theory: the answer is 0..4 and each case is testable."""
    if n == 0:
        return 0
    if isqrt(n) ** 2 == n:
        return 1
    for a in range(1, isqrt(n) + 1):
        rest = n - a * a
        if isqrt(rest) ** 2 == rest:
            return 2
    m = n
    while m % 4 == 0:
        m //= 4
    if m % 8 == 7:
        return 4
    return 3


# Minimal interview version
def minimal(n):
    dp = [0] + [float("inf")] * n
    for m in range(1, n + 1):
        s = 1
        while s * s <= m:
            dp[m] = min(dp[m], dp[m - s * s] + 1)
            s += 1
    return dp[n]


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
