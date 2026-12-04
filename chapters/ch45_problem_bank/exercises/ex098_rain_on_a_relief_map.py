"""
Exercise 098 — Rain Trapped on a Relief Map                [Tier: ○ Reference]
Chapter 45 · Heaps · Advanced · Pattern: Boundary min-heap flood (Dijkstra-like) · Target time: 40 min

Problem
-------
A rectangular relief map gives the height of each unit cell. After heavy rain, water
settles on cells wherever it cannot drain off the map edge; water flows between
4-neighbouring cells. Return the total volume of water trapped. (Resembles the
well-known "Trapping Rain Water II" problem.)
See also: Chapter 12 ex08 (trapping rain water in 1-D) — in 2-D the two-pointer trick
no longer works; the lowest point of the surrounding wall must come from a heap.

Examples
--------
>>> solve([[1, 4, 3, 1, 3, 2], [3, 2, 1, 3, 2, 4], [2, 3, 3, 2, 3, 1]])
4
>>> solve([[3, 3, 3], [3, 1, 3], [3, 3, 3]])
2
>>> solve([[5]])
0

Constraints
-----------
- 0 <= rows, cols <= 200
- 0 <= height <= 2 * 10^4

Hidden edge cases
-----------------
- Fewer than 3 rows or 3 columns: every cell is on the edge, nothing is trapped.
- A gap in the wall lets the basin drain to the gap's height, not to zero.
- Nested basins at different levels.

Hints
-----
1. Water above a cell is limited by the lowest point on the best escape route to the
   edge — a "lowest peak" path problem, seen from the outside in.
2. Start with all edge cells in a min-heap. Pop the lowest wall cell; any unvisited
   neighbour lower than it holds (wall - neighbour) water and becomes part of the wall
   at the wall's height.

Follow-ups
----------
- Return the water level grid, not just the total.
- Water may also drain into marked sink cells inside the map (seed them too).
- 3-D voxel version: same algorithm with six neighbours.

Common wrong answers
--------------------
- Applying the 1-D formula per row and per column and taking a minimum.
- Pushing a neighbour with its own height instead of max(height, current level),
  which lets water leak through raised basins.
- Forgetting to mark boundary cells visited before the flood.
"""
from __future__ import annotations

import heapq

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def brute_force(heights: list[list[int]]) -> int:
    """Per-cell minimax escape height, one small Dijkstra per interior cell."""
    raise NotImplementedError("TODO")


def relaxation(heights: list[list[int]]) -> int:
    """Iterate level = max(height, min neighbour level) to a fixed point."""
    raise NotImplementedError("TODO")


def solve(heights: list[list[int]]) -> int:
    """Flood inward from the boundary, always expanding the lowest wall cell."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(hm):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [
        [[1, 4, 3, 1, 3, 2], [3, 2, 1, 3, 2, 4], [2, 3, 3, 2, 3, 1]],
        [[3, 3, 3], [3, 1, 3], [3, 3, 3]],
        [[5]],
        [],
        [[3, 3, 3, 3], [3, 0, 0, 1], [3, 3, 3, 3]],
        [[9, 9, 9, 9, 9], [9, 2, 9, 1, 9], [9, 9, 9, 9, 9]],
        [[5, 5, 5, 5, 5], [5, 1, 1, 1, 5], [5, 1, 3, 1, 5], [5, 1, 1, 1, 5], [5, 5, 5, 5, 5]],
    ]
    for grid in cases:
        print(f"{grid} -> {solve(grid)}")
    size = 200
    bowl = [[abs(r - size // 2) + abs(c - size // 2) for c in range(size)] for r in range(size)]
    rim = [[10_000 if r in (0, size - 1) or c in (0, size - 1) else 0 for c in range(size)] for r in range(size)]
    print(f"200x200 diamond bowl -> {solve(bowl)}; walled flat basin -> {solve(rim)}")
    print(f"brute force agrees: {all(brute_force(g) == solve(g) for g in cases)}")
    print(f"relaxation agrees: {all(relaxation(g) == solve(g) for g in cases)}")
    print(f"minimal: {minimal(cases[0])}")


if __name__ == "__main__":
    main()
