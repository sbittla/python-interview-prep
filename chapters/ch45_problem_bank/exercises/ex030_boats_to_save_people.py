"""
Exercise 030 — Fewest Boats for a Rescue                     [Tier: ★ Core]
Chapter 45 · Two pointers · Intermediate · Pattern: Sort + greedy pairing from both ends · Target time: 15 min

Problem
-------
`weights[i]` is the weight of person i. Every boat carries at most two people and at
most `limit` total weight; every single person weighs at most `limit`. Return the
minimum number of boats needed to carry everyone. (Resembles the well-known "Boats to
Save People" problem.)

Examples
--------
>>> solve([1, 2], 3)
1
>>> solve([3, 2, 2, 1], 3)
3
>>> solve([3, 5, 3, 4], 5)
4

Constraints
-----------
- 0 <= len(weights) <= 5 * 10^4
- 1 <= weights[i] <= limit <= 3 * 10^4

Hidden edge cases
-----------------
- Nobody: 0 boats.
- A pair whose total equals `limit` exactly is allowed.
- Everyone weighs `limit`: one boat each.
- Many light people: still at most two per boat, so ceil(n / 2) at best.

Hints
-----
1. Look at the heaviest person. Who is the best partner for them, if anyone?
2. If even the lightest person cannot ride with the heaviest, nobody can.

Follow-ups
----------
- Boats carry up to three people: the greedy no longer works; think DP or matching.
- Return the actual pairings, not just the count.

Common wrong answers
--------------------
- Pairing the heaviest with the next-heaviest (wastes capacity).
- Pairing the two lightest first, which can leave heavy people stranded alone.
- Forgetting the `lo == hi` case: one last person still needs a boat.
"""
from __future__ import annotations

from functools import lru_cache


def brute_force(weights: list[int], limit: int) -> int:
    """Exhaustive pairing over bitmasks (n <= ~14)."""
    raise NotImplementedError("TODO")


def solve(weights: list[int], limit: int) -> int:
    """Sort; heaviest takes a boat and brings the lightest along if possible."""
    raise NotImplementedError("TODO")


def counting_version(weights: list[int], limit: int) -> int:
    """Same greedy over a counting sort: O(n + limit)."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(weights, limit):
    raise NotImplementedError("TODO")


def main() -> None:
    for weights, limit in (([1, 2], 3), ([3, 2, 2, 1], 3), ([3, 5, 3, 4], 5), ([], 4),
                           ([2, 2], 4), ([5, 5, 5], 5), ([1, 1, 1, 1, 1], 10)):
        print(f"weights={weights} limit={limit} -> boats needed: {solve(weights, limit)}")
    sample = [4, 1, 3, 2, 5, 2, 3]
    print(f"brute force agrees: {brute_force(sample, 5) == solve(sample, 5)}")
    print(f"counting version agrees: {counting_version(sample, 5) == solve(sample, 5)}")
    print(f"minimal version: {minimal(sample, 5)}")


if __name__ == "__main__":
    main()
