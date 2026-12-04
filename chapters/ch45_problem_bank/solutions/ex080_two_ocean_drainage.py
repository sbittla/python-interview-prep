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

Approach ladder
---------------
1. Brute force — from every cell, run a downhill BFS and record which oceans it
   touches. O((rc)^2) time, O(rc) space. Fine for 10 x 10, hopeless for 200 x 200.
2. Optimal — two reverse BFS passes, each seeded with one ocean's border cells and
   moving uphill. A cell drains to an ocean exactly when the reverse walk from that
   ocean reaches it. O(rc) time and space. We move up because each cell is visited
   at most twice in total instead of once per starting cell.

Complexity
----------
Optimal: O(rows * cols) time, O(rows * cols) space.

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
    if not heights or not heights[0]:
        return []
    rows, cols = len(heights), len(heights[0])
    out = []
    for sr in range(rows):
        for sc in range(cols):
            west = east = False
            seen = {(sr, sc)}
            queue = deque([(sr, sc)])
            while queue:
                r, c = queue.popleft()
                west |= r == 0 or c == 0
                east |= r == rows - 1 or c == cols - 1
                for dr, dc in DIRS:
                    nr, nc = r + dr, c + dc
                    if (0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen
                            and heights[nr][nc] <= heights[r][c]):
                        seen.add((nr, nc))
                        queue.append((nr, nc))
            if west and east:
                out.append((sr, sc))
    return out


def _uphill(heights: list[list[int]], seeds: list[tuple[int, int]]) -> set[tuple[int, int]]:
    rows, cols = len(heights), len(heights[0])
    seen = set(seeds)
    queue = deque(seen)
    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if (0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen
                    and heights[nr][nc] >= heights[r][c]):
                seen.add((nr, nc))
                queue.append((nr, nc))
    return seen


def solve(heights: list[list[int]]) -> list[tuple[int, int]]:
    """Two reverse (uphill) BFS passes from the ocean borders, then intersect."""
    if not heights or not heights[0]:
        return []
    rows, cols = len(heights), len(heights[0])
    west = [(0, c) for c in range(cols)] + [(r, 0) for r in range(rows)]
    east = [(rows - 1, c) for c in range(cols)] + [(r, cols - 1) for r in range(rows)]
    return sorted(_uphill(heights, west) & _uphill(heights, east))


# Minimal interview version
def minimal(h):
    if not h or not h[0]:
        return []
    R, C = len(h), len(h[0])

    def bfs(q):
        seen, q = set(q), list(q)
        while q:
            r, c = q.pop()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen and h[nr][nc] >= h[r][c]:
                    seen.add((nr, nc))
                    q.append((nr, nc))
        return seen

    w = bfs([(0, c) for c in range(C)] + [(r, 0) for r in range(R)])
    e = bfs([(R - 1, c) for c in range(C)] + [(r, C - 1) for r in range(R)])
    return sorted(w & e)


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
