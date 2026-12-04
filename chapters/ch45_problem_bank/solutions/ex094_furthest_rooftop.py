"""
Exercise 094 — Furthest Rooftop With Bricks and Ladders    [Tier: ★ Core]
Chapter 45 · Heaps · Intermediate · Pattern: Size-bounded min-heap (regret greedy) · Target time: 25 min

Problem
-------
Rooftops have heights `heights[0..n-1]` and you start on rooftop 0, moving right one
rooftop at a time. Stepping down or level is free. Stepping up by d needs either one
ladder (any height) or d bricks. Given `bricks` and `ladders`, return the index of the
furthest rooftop you can reach. (Resembles the well-known "Furthest Building You Can
Reach" problem.)

Examples
--------
>>> solve([4, 2, 7, 6, 9, 14, 12], 5, 1)
4
>>> solve([4, 12, 2, 7, 3, 18, 20, 3, 19], 10, 2)
7
>>> solve([3, 19], 87, 1)
1

Constraints
-----------
- 1 <= n <= 10^5
- 1 <= height <= 10^6
- 0 <= bricks <= 10^9; 0 <= ladders <= n

Hidden edge cases
-----------------
- A single rooftop: answer 0.
- No bricks and no ladders: you stop before the first upward step.
- More ladders than climbs: you reach the end without bricks.

Hints
-----
1. Ladders are worth the most on the biggest climbs. You do not know the biggest
   climbs in advance, so decide provisionally and fix it later.
2. Give every climb a ladder while you have them; keep those climbs in a min-heap.
   When you run out, move the SMALLEST laddered climb onto bricks.

Approach ladder
---------------
1. Brute force — for each target index, collect the climbs so far, put ladders on the
   largest ones and check the rest fit in the bricks. O(n^2 log n) time, O(n) space.
2. Binary search — the check is monotone in the target, so binary search it.
   O(n log^2 n) time, O(n) space.
3. Optimal — one left-to-right pass with a min-heap holding at most `ladders` climbs;
   when it overflows, pop the smallest and pay for it with bricks; stop when bricks
   go negative. O(n log L) time, O(L) space. We move up because each climb is pushed
   and popped at most once.

Complexity
----------
Optimal: O(n log L) time, O(L) space, with L = ladders.

Follow-ups
----------
- Return which climbs used ladders.
- Ladders have limited lengths (sort ladders, match greedily).
- You may move left as well: graph search with resource state.

Common wrong answers
--------------------
- Greedy "use bricks first, ladders when bricks run out", which wastes ladders on
  small climbs.
- Counting downward steps as climbs.
- Returning i + 1 instead of i when the climb into rooftop i + 1 fails.
"""
from __future__ import annotations

import heapq


def _fits(heights: list[int], target: int, bricks: int, ladders: int) -> bool:  # keep
    climbs = sorted((heights[i + 1] - heights[i] for i in range(target) if heights[i + 1] > heights[i]),
                    reverse=True)
    return sum(climbs[ladders:]) <= bricks


def brute_force(heights: list[int], bricks: int, ladders: int) -> int:
    """Check each target index from scratch."""
    best = 0
    for target in range(len(heights)):
        if not _fits(heights, target, bricks, ladders):
            break
        best = target
    return best


def binary_search(heights: list[int], bricks: int, ladders: int) -> int:
    """Largest target index for which the check passes."""
    lo, hi = 0, len(heights) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if _fits(heights, mid, bricks, ladders):
            lo = mid
        else:
            hi = mid - 1
    return lo


def solve(heights: list[int], bricks: int, ladders: int) -> int:
    """Min-heap of laddered climbs; overflow moves the smallest climb onto bricks."""
    laddered: list[int] = []
    for i in range(len(heights) - 1):
        climb = heights[i + 1] - heights[i]
        if climb <= 0:
            continue
        heapq.heappush(laddered, climb)
        if len(laddered) > ladders:
            bricks -= heapq.heappop(laddered)
            if bricks < 0:
                return i
    return len(heights) - 1


# Minimal interview version
def minimal(h, bricks, ladders):
    q = []
    for i in range(len(h) - 1):
        d = h[i + 1] - h[i]
        if d > 0:
            heapq.heappush(q, d)
            if len(q) > ladders:
                bricks -= heapq.heappop(q)
                if bricks < 0:
                    return i
    return len(h) - 1


def main() -> None:
    cases = [
        ([4, 2, 7, 6, 9, 14, 12], 5, 1),
        ([4, 12, 2, 7, 3, 18, 20, 3, 19], 10, 2),
        ([3, 19], 87, 1),
        ([5], 0, 0),
        ([1, 2, 3], 0, 0),
        ([1, 5, 1, 5, 1, 5], 0, 5),
        ([1, 3, 6, 10], 3, 1),
    ]
    for heights, bricks, ladders in cases:
        print(f"heights={heights} bricks={bricks} ladders={ladders} -> {solve(heights, bricks, ladders)}")
    stairs = list(range(1, 100_001))
    print(f"100000 steps of +1, 50000 bricks, 10 ladders -> {solve(stairs, 50_000, 10)}")
    print(f"brute force agrees: {all(brute_force(*c) == solve(*c) for c in cases)}")
    print(f"binary search agrees: {all(binary_search(*c) == solve(*c) for c in cases)}")
    print(f"minimal: {minimal([4, 2, 7, 6, 9, 14, 12], 5, 1)}")


if __name__ == "__main__":
    main()
