"""
Exercise 088 — Route With the Lowest Peak                  [Tier: ★ Core]
Chapter 45 · Graphs · Advanced · Pattern: Minimax path (Dijkstra on max) · Target time: 30 min

Problem
-------
A hiker crosses a rectangular grid of elevations from the top-left cell to the
bottom-right cell, moving up, down, left or right. The "peak" of a route is the
highest elevation on it, including the start and the end. Return the smallest
possible peak over all routes. (Resembles the well-known "Swim in Rising Water"
problem, generalised to rectangular grids with repeated values.)

Examples
--------
>>> solve([[0, 2], [1, 3]])
3
>>> solve([[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16], [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]])
16
>>> solve([[7]])
7

Constraints
-----------
- 1 <= rows, cols <= 300
- 0 <= elevation <= 10^9; values may repeat.

Hidden edge cases
-----------------
- The answer is never below max(start, end).
- A single cell: the answer is that cell.
- The best route can be long and winding (a spiral), so a greedy "always step to the
  lowest neighbour" walk fails.

Hints
-----
1. If you fix a ceiling T, can you check in O(rc) whether a route exists using only
   cells <= T?
2. That check is monotone in T, so binary search works. Better still: Dijkstra where a
   route's cost is its maximum, not its sum.

Approach ladder
---------------
1. Brute force — try each distinct elevation as the ceiling in increasing order and
   BFS. O(rc * D) time where D is the number of distinct values; O(rc) space.
2. Binary search + BFS — binary search over the sorted distinct elevations.
   O(rc log D) time, O(rc) space.
3. Optimal — Dijkstra with cost = max along the path: pop the cell with the lowest
   peak so far; the first time the target is popped its peak is final.
   O(rc log(rc)) time, O(rc) space. We move up because it explores only what is
   needed and generalises to any "minimise the bottleneck" path. (Union-find adding
   cells in increasing order also works in O(rc log(rc)).)

Complexity
----------
Optimal: O(rc log(rc)) time, O(rc) space.

Follow-ups
----------
- "Path with minimum effort": the cost is the largest absolute step difference.
- Return the route itself (keep parent pointers).
- Maximise the minimum instead (widest path): flip to a max-heap.

Common wrong answers
--------------------
- Summing elevations (plain Dijkstra) instead of taking the maximum.
- Forgetting the start cell's own elevation.
- Greedy walk to the lowest neighbour without a priority queue.
- Finalising a cell when it is pushed rather than when it is popped: a later push can
  carry a lower peak.
"""
from __future__ import annotations

import heapq
from collections import deque

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _reachable(grid: list[list[int]], ceiling: int) -> bool:  # keep
    rows, cols = len(grid), len(grid[0])
    if grid[0][0] > ceiling:
        return False
    seen = [[False] * cols for _ in range(rows)]
    seen[0][0] = True
    queue = deque([(0, 0)])
    while queue:
        r, c = queue.popleft()
        if (r, c) == (rows - 1, cols - 1):
            return True
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and not seen[nr][nc] and grid[nr][nc] <= ceiling:
                seen[nr][nc] = True
                queue.append((nr, nc))
    return False


def brute_force(grid: list[list[int]]) -> int:
    """Increasing ceilings, one BFS each."""
    for ceiling in sorted({v for row in grid for v in row}):
        if _reachable(grid, ceiling):
            return ceiling
    raise AssertionError("unreachable: the maximum ceiling always works")


def binary_search(grid: list[list[int]]) -> int:
    """Binary search the smallest workable ceiling among distinct values."""
    values = sorted({v for row in grid for v in row})
    lo, hi = 0, len(values) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if _reachable(grid, values[mid]):
            hi = mid
        else:
            lo = mid + 1
    return values[lo]


def solve(grid: list[list[int]]) -> int:
    """Dijkstra where a route's cost is the highest elevation on it."""
    rows, cols = len(grid), len(grid[0])
    best = [[None] * cols for _ in range(rows)]
    heap = [(grid[0][0], 0, 0)]
    while heap:
        peak, r, c = heapq.heappop(heap)
        if best[r][c] is not None:
            continue
        best[r][c] = peak
        if (r, c) == (rows - 1, cols - 1):
            return peak
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and best[nr][nc] is None:
                heapq.heappush(heap, (max(peak, grid[nr][nc]), nr, nc))
    raise AssertionError("target always reachable in a grid")


# Minimal interview version
def minimal(g):
    R, C = len(g), len(g[0])
    h, seen = [(g[0][0], 0, 0)], set()
    while h:
        t, r, c = heapq.heappop(h)
        if (r, c) in seen:
            continue
        if (r, c) == (R - 1, C - 1):
            return t
        seen.add((r, c))
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen:
                heapq.heappush(h, (max(t, g[nr][nc]), nr, nc))


def main() -> None:
    spiral = [[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16],
              [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]]
    cases = [[[0, 2], [1, 3]], spiral, [[7]], [[5, 1, 9]], [[1, 9, 1], [1, 9, 1], [1, 1, 1]],
             [[3, 3], [3, 3]]]
    for grid in cases:
        print(f"{grid} -> peak {solve(grid)}")
    size = 300
    snake = [[(r * size + c) if r % 2 == 0 else (r * size + size - 1 - c) for c in range(size)]
             for r in range(size)]
    print(f"300x300 snake grid -> peak {solve(snake)}")
    print(f"brute force agrees: {all(brute_force(g) == solve(g) for g in cases)}")
    print(f"binary search agrees: {all(binary_search(g) == solve(g) for g in cases)}")
    print(f"minimal: {minimal(spiral)}")


if __name__ == "__main__":
    main()
