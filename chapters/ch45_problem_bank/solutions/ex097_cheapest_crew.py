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

Approach ladder
---------------
1. Brute force — every k-subset: pay = max ratio * sum quality. O(C(n, k) * k) time.
2. Captain scan — for each captain, sort the earlier workers' qualities and take the
   k - 1 smallest. O(n^2 log n) time, O(n) space.
3. Optimal — sort by ratio once and sweep, keeping a max-heap of the k smallest
   qualities and their running sum; when the heap has k entries, evaluate
   ratio * sum. O(n log n) time, O(n) space. We move up because each worker is
   pushed and popped once.

Complexity
----------
Optimal: O(n log n) time, O(n) space.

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
    best = None
    for crew in combinations(range(len(quality)), k):
        rate = max(wage[i] / quality[i] for i in crew)
        cost = rate * sum(quality[i] for i in crew)
        best = cost if best is None else min(best, cost)
    return best


def captain_scan(quality: list[int], wage: list[int], k: int) -> float:
    """Try each worker as captain; pick the k - 1 smallest qualities before it."""
    order = sorted(range(len(quality)), key=lambda i: wage[i] / quality[i])
    best = None
    for pos in range(k - 1, len(order)):
        cap = order[pos]
        others = sorted(quality[i] for i in order[:pos])[: k - 1]
        cost = wage[cap] / quality[cap] * (quality[cap] + sum(others))
        best = cost if best is None else min(best, cost)
    return best


def solve(quality: list[int], wage: list[int], k: int) -> float:
    """Sweep by ratio with a max-heap holding the k smallest qualities."""
    workers = sorted((w / q, q) for q, w in zip(quality, wage))
    heap: list[int] = []
    total = 0
    best = float("inf")
    for ratio, q in workers:
        heapq.heappush(heap, -q)
        total += q
        if len(heap) > k:
            total += heapq.heappop(heap)  # drop the largest quality (stored negated)
        if len(heap) == k:
            best = min(best, ratio * total)
    return best


# Minimal interview version
def minimal(quality, wage, k):
    h, s, best = [], 0, float("inf")
    for r, q in sorted((w / q, q) for q, w in zip(quality, wage)):
        heapq.heappush(h, -q)
        s += q
        if len(h) > k:
            s += heapq.heappop(h)
        if len(h) == k:
            best = min(best, r * s)
    return best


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
