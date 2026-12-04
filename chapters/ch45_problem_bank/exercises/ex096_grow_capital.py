"""
Exercise 096 — Grow Capital With At Most K Projects        [Tier: ★ Core]
Chapter 45 · Heaps · Advanced · Pattern: Sorted unlock list + max-heap of profits · Target time: 30 min

Problem
-------
A start-up has capital `w`. Project i needs `capital[i]` on hand to start (the money
is not spent) and adds `profits[i]` to capital when finished. Projects run one after
another, each at most once, and at most `k` may be done. Return the largest capital
you can end with. (Resembles the well-known "IPO" problem.)

Examples
--------
>>> solve(2, 0, [1, 2, 3], [0, 1, 1])
4
>>> solve(3, 0, [1, 2, 3], [0, 1, 2])
6
>>> solve(1, 0, [5], [1])
0

Constraints
-----------
- 1 <= k <= 10^5; 0 <= w <= 10^9
- 1 <= n <= 10^5; 0 <= profits[i] <= 10^4; 0 <= capital[i] <= 10^9

Hidden edge cases
-----------------
- Nothing is affordable at the start: return w unchanged.
- k larger than n.
- Zero-profit projects: taking them never hurts but never helps.

Hints
-----
1. Capital never decreases, so the set of affordable projects only grows.
2. Among the affordable projects, always take the most profitable one: it unlocks at
   least as much as any other choice.
3. Sort projects by required capital; move newly affordable ones into a max-heap of
   profits as w grows.

Follow-ups
----------
- Projects take time and you have a deadline (scheduling with a heap).
- Projects can run in parallel up to c at a time.
- Return the chosen project indices.

Common wrong answers
--------------------
- Taking the cheapest project (lowest capital) instead of the most profitable
  affordable one.
- Re-scanning the sorted list from the start every round (quadratic).
- Not stopping early when the heap is empty, popping from an empty heap.
"""
from __future__ import annotations

import heapq
from itertools import permutations


def brute_force(k: int, w: int, profits: list[int], capital: list[int]) -> int:
    """Every ordered selection of up to k projects that is affordable step by step."""
    raise NotImplementedError("TODO")


def greedy_scan(k: int, w: int, profits: list[int], capital: list[int]) -> int:
    """Each round, scan for the most profitable affordable unused project."""
    raise NotImplementedError("TODO")


def solve(k: int, w: int, profits: list[int], capital: list[int]) -> int:
    """Unlock projects in capital order into a max-heap of profits."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(k, w, profits, capital):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [
        (2, 0, [1, 2, 3], [0, 1, 1]),
        (3, 0, [1, 2, 3], [0, 1, 2]),
        (1, 0, [5], [1]),
        (10, 1, [1, 1, 1], [0, 1, 2]),
        (2, 5, [0, 0, 7], [5, 5, 6]),
    ]
    for k, w, profits, capital in cases:
        print(f"k={k} w={w} profits={profits} capital={capital} -> {solve(k, w, profits, capital)}")
    n = 100_000
    profits = [1] * n
    capital = list(range(n))
    print(f"chain of {n} unit projects -> {solve(n, 0, profits, capital)}")
    print(f"brute force agrees: {all(brute_force(*c) == solve(*c) for c in cases)}")
    print(f"greedy scan agrees: {all(greedy_scan(*c) == solve(*c) for c in cases)}")
    print(f"minimal: {minimal(3, 0, [1, 2, 3], [0, 1, 2])}")


if __name__ == "__main__":
    main()
