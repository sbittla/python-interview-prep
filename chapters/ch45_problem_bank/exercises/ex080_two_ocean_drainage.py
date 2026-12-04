"""
Exercise 080 — Two-Ocean Drainage                          [Tier: ★ Core]
Chapter 45 · Graphs · Intermediate · Pattern: Reverse multi-source BFS · Target time: 20 min

Problem
-------
An island is a grid of heights. The west ocean touches the top row and the left
column; the east ocean touches the bottom row and the right column. Rain on a cell
flows to any 4-neighbour whose height is less than or equal to the current height,
and from a border cell straight into the ocean(s) that border touches. Return every
cell `(r, c)` whose rain can reach BOTH oceans, sorted row-major. (Resembles the
well-known "Pacific Atlantic Water Flow" problem.)

Examples
--------
>>> solve([[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]])
[(0, 4), (1, 3), (1, 4), (2, 2), (3, 0), (3, 1), (4, 0)]
>>> solve([[1]])
[(0, 0)]
>>> solve([])
[]

Constraints
-----------
- 0 <= rows, cols <= 200
- 0 <= height <= 10^5

Hidden edge cases
-----------------
- A single row or a single column: every cell touches both oceans.
- Equal heights: water flows across a flat plateau in both directions.
- A 200 x 200 all-equal grid: a recursive flood fill reaches depth 40 000 and
  overflows the call stack; use an explicit queue.

Hints
-----
1. Asking "where can this cell's water go?" for every cell repeats a lot of work.
2. Ask the reverse: "which cells can drain INTO the west ocean?" Start from the west
   border and walk uphill (to neighbours that are >= the current height).
3. Do the same for the east ocean and intersect the two sets.

Follow-ups
----------
- Return the cells that reach exactly one ocean.
- Diagonal flow allowed: change the neighbour list to 8 directions.
- Streaming height updates: which answers can change after one cell is raised?

Common wrong answers
--------------------
- Reverse walk going downhill instead of uphill (the comparison flips in reverse).
- Using strict > and missing flat plateaus.
- Seeding the west ocean with the bottom row, or forgetting the corners belong to both
  border lists.
- Recursive DFS that crashes with RecursionError on large flat grids.
"""
from __future__ import annotations

from collections import deque

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def brute_force(heights: list[list[int]]) -> list[tuple[int, int]]:
    """Downhill BFS from every cell."""
    raise NotImplementedError("TODO")


def _uphill(heights: list[list[int]], seeds: list[tuple[int, int]]) -> set[tuple[int, int]]:
    raise NotImplementedError("TODO")


def solve(heights: list[list[int]]) -> list[tuple[int, int]]:
    """Two reverse (uphill) BFS passes from the ocean borders, then intersect."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(h):
    raise NotImplementedError("TODO")


def main() -> None:
    grid = [[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]]
    print(f"classic 5x5 -> {solve(grid)}")
    print(f"single cell -> {solve([[1]])}")
    print(f"single row  -> {solve([[3, 1, 2]])}")
    print(f"empty       -> {solve([])}")
    print(f"pit in middle -> {solve([[3, 3, 3], [3, 1, 3], [3, 3, 3]])}")
    flat = [[7] * 200 for _ in range(200)]
    print(f"200x200 flat grid: {len(solve(flat))} cells reach both")
    print(f"brute force agrees: {brute_force(grid) == solve(grid)}")
    print(f"minimal: {minimal([[2, 1], [1, 2]])}")


if __name__ == "__main__":
    main()
