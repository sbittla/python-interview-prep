"""
Exercise 117 — Cheapest Order to Cut a Rod                     [Tier: ◆ Extended]
Chapter 45 · Dynamic programming · Advanced · Pattern: Interval DP over sorted cut points · Target time: 35 min

Problem
-------
A rod of length L must be cut at every position listed in cuts (distinct integers
strictly between 0 and L). Each cut costs the length of the piece being cut at that
moment, and you may perform the cuts in any order. Return the minimum total cost.
(Resembles the well-known "Minimum Cost to Cut a Stick" problem.) See also: Chapter 19
ex08 (burst balloons) — same "choose the action that splits the interval" structure.

Examples
--------
>>> solve(7, [1, 3, 4, 5])
16
>>> solve(9, [5, 6, 1, 4, 2])
22
>>> solve(10, [])
0

Constraints
-----------
- 2 <= L <= 10^6; 0 <= len(cuts) <= 100; cuts are distinct, 0 < c < L, in any order.

Hidden edge cases
-----------------
- No cuts: cost 0.
- One cut: cost L whatever its position.
- Cuts arrive unsorted; the DP needs them sorted with 0 and L added as sentinels.
- L can be huge, so never build a table indexed by length.

Hints
-----
1. The first cut made inside a piece (a, b) costs b - a and splits it into two independent pieces.
2. Sort the cuts, add 0 and L, and let cost(i, j) be the best cost for the piece between
   points i and j: min over k in (i, j) of cost(i, k) + cost(k, j) + (p[j] - p[i]).
3. Fill by increasing interval width.

Follow-ups
----------
- Knuth's optimisation: the best split index is monotone in i and j, giving O(c^2).
- Return the actual cut order (store the best k per interval, then a pre-order walk).
- Merging piles of stones (merge cost = sum) is the same DP read backwards.

Common wrong answers
--------------------
- Greedy: always cut nearest the middle of the piece — L = 28, cuts [9, 13, 18, 23]
  costs 66 that way, but the optimum is 65.
- Forgetting to sort the cuts before using them as interval endpoints.
- Indexing the table by length L instead of by cut index.
"""
from __future__ import annotations

import bisect
from functools import lru_cache
from itertools import permutations


def brute_force(length: int, cuts: list[int]) -> int:
    """Try every cutting order (tiny inputs only)."""
    raise NotImplementedError("TODO")


def memoised(length: int, cuts: list[int]) -> int:
    raise NotImplementedError("TODO")


def solve(length: int, cuts: list[int]) -> int:
    """Interval DP by increasing width over sorted points."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(n, cuts):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [(7, [1, 3, 4, 5]), (9, [5, 6, 1, 4, 2]), (10, []), (10, [3]), (30, [29, 1, 2, 3, 27, 28])]
    for length, cuts in cases:
        print(f"L={length:3} cuts={cuts} -> {solve(length, cuts)}")
    many = [i * i % 997 + 1 for i in range(1, 101)]
    many = sorted(set(many))
    print(f"L=1000 with {len(many)} cuts -> {solve(1000, many)}")
    print(f"brute force agrees on small cases: {all(brute_force(*c) == solve(*c) for c in cases)}")
    print(f"memoised and minimal agree on the big case: {memoised(1000, many) == minimal(1000, many) == solve(1000, many)}")


if __name__ == "__main__":
    main()
