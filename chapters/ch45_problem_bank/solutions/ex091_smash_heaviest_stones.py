"""
Exercise 091 — Smash the Two Heaviest Stones               [Tier: ★ Core]
Chapter 45 · Heaps · Beginner · Pattern: Max-heap via negation · Target time: 10 min

Problem
-------
You have a pile of stones with positive integer weights. Repeatedly take the two
heaviest stones x >= y and smash them: if x == y both vanish, otherwise a stone of
weight x - y goes back on the pile. When at most one stone is left, return its weight,
or 0 if the pile is empty. (Resembles the well-known "Last Stone Weight" problem.)

Examples
--------
>>> solve([2, 7, 4, 1, 8, 1])
1
>>> solve([3, 3])
0
>>> solve([5])
5

Constraints
-----------
- 0 <= len(stones) <= 10^5
- 1 <= weight <= 10^9

Hidden edge cases
-----------------
- Empty input returns 0.
- All stones equal and an even count: everything vanishes.
- The caller's list must not be modified.

Hints
-----
1. You need "largest" over and over while the pile changes: that is a heap.
2. Python's heapq is a min-heap; store negated weights.

Approach ladder
---------------
1. Brute force — sort the pile every round and take the last two. O(n^2 log n) time,
   O(n) space.
2. Optimal — heapify the negated weights once, then pop two / push one per round.
   O(n log n) time, O(n) space. We move up because each round costs O(log n) instead
   of a full sort.

Complexity
----------
Optimal: O(n log n) time, O(n) extra space.

Follow-ups
----------
- Smash ANY two stones to minimise the final weight: that is a subset-sum DP
  ("Last Stone Weight II").
- Return the full sequence of smashes for debugging.
- Weights arrive in a stream between smashes.

Common wrong answers
--------------------
- Using heapq directly and smashing the two LIGHTEST stones.
- Pushing back y - x (negative) because of sign confusion with negated values.
- Calling heapify on the caller's list and mutating it.
"""
from __future__ import annotations

import heapq


def brute_force(stones: list[int]) -> int:
    """Sort every round."""
    pile = list(stones)
    while len(pile) > 1:
        pile.sort()
        x, y = pile.pop(), pile.pop()
        if x != y:
            pile.append(x - y)
    return pile[0] if pile else 0


def solve(stones: list[int]) -> int:
    """Max-heap of negated weights."""
    heap = [-w for w in stones]
    heapq.heapify(heap)
    while len(heap) > 1:
        x = -heapq.heappop(heap)
        y = -heapq.heappop(heap)
        if x != y:
            heapq.heappush(heap, -(x - y))
    return -heap[0] if heap else 0


# Minimal interview version
def minimal(stones):
    h = [-s for s in stones]
    heapq.heapify(h)
    while len(h) > 1:
        a, b = heapq.heappop(h), heapq.heappop(h)
        if a != b:
            heapq.heappush(h, a - b)
    return -h[0] if h else 0


def main() -> None:
    for stones in ([2, 7, 4, 1, 8, 1], [3, 3], [5], [], [10, 4, 2, 10], [1] * 7):
        print(f"{stones} -> {solve(stones)}")
    big = list(range(1, 100_001))
    print(f"weights 1..100000 -> {solve(big)}")
    sample = [9, 3, 7, 7, 2]
    print(f"brute force agrees: {brute_force(sample) == solve(sample)}")
    print(f"minimal: {minimal([2, 7, 4, 1, 8, 1])}")


if __name__ == "__main__":
    main()
