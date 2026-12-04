"""
Exercise 097 — Cheapest Crew of K Workers                  [Tier: ◆ Extended]
Chapter 45 · Heaps · Advanced · Pattern: Sort by ratio + size-k max-heap · Target time: 35 min

Problem
-------
Worker i has a skill score `quality[i]` and a minimum acceptable pay `wage[i]`. You must
hire exactly `k` workers under two rules: everyone in the crew is paid in proportion
to their quality (same pay per quality point), and nobody is paid below their
minimum. Return the smallest possible total pay. (Resembles the well-known "Minimum
Cost to Hire K Workers" problem.)

Examples
--------
>>> round(solve([10, 20, 5], [70, 50, 30], 2), 5)
105.0
>>> round(solve([3, 1, 10, 10, 1], [4, 8, 2, 2, 7], 3), 5)
30.66667
>>> solve([4], [8], 1)
8.0

Constraints
-----------
- 1 <= k <= n <= 10^4
- 1 <= quality[i], wage[i] <= 10^4

Hidden edge cases
-----------------
- k == n: everyone is hired; the pay rate is the largest wage/quality ratio.
- k == 1: the answer is simply min(wage).
- Ties in ratio: any of the tied workers can be the "captain".

Hints
-----
1. In any crew, the pay rate is set by the worker with the largest wage / quality
   ratio (the "captain"); total pay = captain's ratio * sum of the crew's quality.
2. Sort workers by ratio. If worker i is the captain, the others must come from
   workers before i, and you want the k - 1 smallest qualities among them.
3. A max-heap of size k keeps the k smallest qualities seen so far and their sum.

Follow-ups
----------
- Return which workers were hired.
- Exact arithmetic: keep ratios as Fractions to avoid floating error.
- A budget instead of k: hire the most workers within the budget.

Common wrong answers
--------------------
- Sorting by wage or by quality instead of by wage/quality ratio.
- Using a min-heap of qualities, which throws away the SMALL qualities you want.
- Evaluating the cost before the heap holds k workers.
- Paying the captain's ratio to a crew that includes someone with a higher ratio.
"""
from __future__ import annotations

import heapq
from itertools import combinations


def brute_force(quality: list[int], wage: list[int], k: int) -> float:
    """Every crew of size k."""
    raise NotImplementedError("TODO")


def captain_scan(quality: list[int], wage: list[int], k: int) -> float:
    """Try each worker as captain; pick the k - 1 smallest qualities before it."""
    raise NotImplementedError("TODO")


def solve(quality: list[int], wage: list[int], k: int) -> float:
    """Sweep by ratio with a max-heap holding the k smallest qualities."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(quality, wage, k):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [
        ([10, 20, 5], [70, 50, 30], 2),
        ([3, 1, 10, 10, 1], [4, 8, 2, 2, 7], 3),
        ([4], [8], 1),
        ([1, 2, 3], [3, 2, 1], 3),
        ([5, 5, 5], [10, 20, 30], 1),
    ]
    for quality, wage, k in cases:
        print(f"quality={quality} wage={wage} k={k} -> {solve(quality, wage, k):.5f}")
    n = 10_000
    quality = [1 + (i * 37) % 997 for i in range(n)]
    wage = [1 + (i * 53) % 1009 for i in range(n)]
    print(f"{n} workers, k=500 -> {solve(quality, wage, 500):.5f}")
    print(f"brute force agrees: {all(abs(brute_force(*c) - solve(*c)) < 1e-9 for c in cases)}")
    print(f"captain scan agrees: {all(abs(captain_scan(*c) - solve(*c)) < 1e-9 for c in cases)}")
    print(f"minimal: {minimal(*cases[1]):.5f}")


if __name__ == "__main__":
    main()
