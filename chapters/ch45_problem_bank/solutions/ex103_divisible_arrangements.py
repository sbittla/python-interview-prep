"""
Exercise 103 — Count Divisibility-Friendly Arrangements      [Tier: ◆ Extended]
Chapter 45 · Recursion and backtracking · Intermediate · Pattern: Constrained permutation backtracking → bitmask memo · Target time: 25 min

Problem
-------
Arrange the integers 1..n in positions 1..n. An arrangement is "friendly" if, at every
position i, the number p placed there satisfies p % i == 0 or i % p == 0. Return how many
friendly arrangements exist. (Resembles the well-known "Beautiful Arrangement" problem.)
See also: Chapter 18 ex03 (plain permutations) — here most branches die early.

Examples
--------
>>> solve(1)
1
>>> solve(2)
2
>>> solve(3)
3

Constraints
-----------
- 0 <= n <= 15 (the empty arrangement counts once for n = 0).

Hidden edge cases
-----------------
- n = 0 returns 1, not 0.
- n = 15 has 24679 friendly arrangements out of 15! ~ 1.3e12 permutations: brute force
  cannot even start.
- The condition is symmetric in (p, i); test both directions.

Hints
-----
1. Fill positions one at a time and only try numbers that are compatible with that position.
2. Which numbers are still free is all that matters for the rest: a bitmask of used numbers.
3. Filling from the last position backwards prunes harder (large positions accept few numbers).

Approach ladder
---------------
1. Brute force — generate all n! permutations and test each. O(n * n!) time, O(n) space.
2. Backtracking — place a compatible unused number at each position, undo on return.
   Worst case still exponential but explores only valid prefixes; O(n) space. Fast enough
   for n <= 15 in practice.
3. Optimal — memoise on the set of used numbers: count(mask) where the next position is
   popcount(mask)+1. O(2^n * n) time, O(2^n) space. We move up because many prefixes reach
   the same set of used numbers and the count from there is identical.

Complexity
----------
Optimal: O(n * 2^n) time, O(2^n) space.

Follow-ups
----------
- Return the lexicographically smallest friendly arrangement.
- Count permutations where |p - i| <= 1 or another local rule (often a simple linear DP).
- Make it iterative: dp over masks in increasing popcount order.

Common wrong answers
--------------------
- Checking only p % i == 0.
- Using 0-indexed positions (every number divides 0).
- Memoising on the position alone, ignoring which numbers are used.
"""
from __future__ import annotations

from functools import lru_cache
from itertools import permutations


def _ok(p: int, i: int) -> bool:
    return p % i == 0 or i % p == 0


def brute_force(n: int) -> int:
    """Test all n! permutations (n <= 8 or so)."""
    return sum(all(_ok(p, i) for i, p in enumerate(perm, 1)) for perm in permutations(range(1, n + 1)))


def backtracking(n: int) -> int:
    """Place compatible unused numbers position by position."""
    used = [False] * (n + 1)

    def place(i: int) -> int:
        if i > n:
            return 1
        total = 0
        for p in range(1, n + 1):
            if not used[p] and _ok(p, i):
                used[p] = True
                total += place(i + 1)
                used[p] = False
        return total

    return place(1)


def solve(n: int) -> int:
    """Bitmask DP, filling positions from n down to 1."""
    full = (1 << n) - 1
    compatible = [[]] + [[p for p in range(1, n + 1) if _ok(p, i)] for i in range(1, n + 1)]
    # dp[mask] = ways to fill the remaining positions given numbers in `mask` are used;
    # the positions filled so far are n, n-1, ..., so the next position is n - popcount(mask).
    dp = [0] * (1 << n)
    dp[full] = 1
    for mask in range(full - 1, -1, -1):
        pos = n - bin(mask).count("1")
        total = 0
        for p in compatible[pos]:
            bit = 1 << (p - 1)
            if not mask & bit:
                total += dp[mask | bit]
        dp[mask] = total
    return dp[0]


# Minimal interview version
def minimal(n):
    @lru_cache(maxsize=None)
    def go(i, mask):
        if i == 0:
            return 1
        return sum(go(i - 1, mask | 1 << p) for p in range(1, n + 1)
                   if not mask >> p & 1 and (p % i == 0 or i % p == 0))

    return go(n, 0)


def main() -> None:
    print("n : count")
    for n in range(0, 16):
        print(f"{n:2}: {solve(n)}")
    print(f"brute force agrees n<=8: {all(brute_force(n) == solve(n) for n in range(9))}")
    print(f"backtracking agrees n<=11: {all(backtracking(n) == solve(n) for n in range(12))}")
    print(f"minimal agrees n<=15: {all(minimal(n) == solve(n) for n in range(16))}")


if __name__ == "__main__":
    main()
