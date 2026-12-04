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
    raise NotImplementedError("TODO")


def backtracking(n: int) -> int:
    """Place compatible unused numbers position by position."""
    raise NotImplementedError("TODO")


def solve(n: int) -> int:
    """Bitmask DP, filling positions from n down to 1."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(n):
    raise NotImplementedError("TODO")


def main() -> None:
    print("n : count")
    for n in range(0, 16):
        print(f"{n:2}: {solve(n)}")
    print(f"brute force agrees n<=8: {all(brute_force(n) == solve(n) for n in range(9))}")
    print(f"backtracking agrees n<=11: {all(backtracking(n) == solve(n) for n in range(12))}")
    print(f"minimal agrees n<=15: {all(minimal(n) == solve(n) for n in range(16))}")


if __name__ == "__main__":
    main()
