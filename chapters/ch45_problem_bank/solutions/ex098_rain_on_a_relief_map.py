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

Approach ladder
---------------
1. Brute force — for each interior cell compute its water level as the minimax
   escape height (minimise over routes to the edge the maximum height met), using a
   per-cell Dijkstra. O((rc)^2 log(rc)) time. Clear but slow.
2. Repeated relaxation — start every interior level at +infinity and repeatedly set
   level = max(height, min neighbour level) until nothing changes. O((rc)^2) worst
   case.
3. Optimal — one global flood from the boundary with a min-heap. Each cell is pushed
   once with level max(its height, the level it was reached from). O(rc log(rc))
   time, O(rc) space. We move up because all cells share one Dijkstra instead of one
   each.

Complexity
----------
Optimal: O(rc log(rc)) time, O(rc) space.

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
    if not heights or not heights[0]:
        return 0
    rows, cols = len(heights), len(heights[0])
    total = 0
    for sr in range(1, rows - 1):
        for sc in range(1, cols - 1):
            best = {(sr, sc): heights[sr][sc]}
            heap = [(heights[sr][sc], sr, sc)]
            done = set()
            level = None
            while heap:
                peak, r, c = heapq.heappop(heap)
                if (r, c) in done:
                    continue
                done.add((r, c))
                if r in (0, rows - 1) or c in (0, cols - 1):
                    level = peak
                    break
                for dr, dc in DIRS:
                    nr, nc = r + dr, c + dc
                    cand = max(peak, heights[nr][nc])
                    if cand < best.get((nr, nc), float("inf")):
                        best[(nr, nc)] = cand
                        heapq.heappush(heap, (cand, nr, nc))
            total += level - heights[sr][sc]
    return total


def relaxation(heights: list[list[int]]) -> int:
    """Iterate level = max(height, min neighbour level) to a fixed point."""
    if not heights or not heights[0]:
        return 0
    rows, cols = len(heights), len(heights[0])
    inf = float("inf")
    level = [[heights[r][c] if r in (0, rows - 1) or c in (0, cols - 1) else inf
              for c in range(cols)] for r in range(rows)]
    changed = True
    while changed:
        changed = False
        for r in range(1, rows - 1):
            for c in range(1, cols - 1):
                new = max(heights[r][c], min(level[r + dr][c + dc] for dr, dc in DIRS))
                if new < level[r][c]:
                    level[r][c] = new
                    changed = True
    return sum(level[r][c] - heights[r][c] for r in range(rows) for c in range(cols))


def solve(heights: list[list[int]]) -> int:
    """Flood inward from the boundary, always expanding the lowest wall cell."""
    if not heights or not heights[0]:
        return 0
    rows, cols = len(heights), len(heights[0])
    seen = [[False] * cols for _ in range(rows)]
    heap = []
    for r in range(rows):
        for c in range(cols):
            if r in (0, rows - 1) or c in (0, cols - 1):
                seen[r][c] = True
                heap.append((heights[r][c], r, c))
    heapq.heapify(heap)
    water = 0
    while heap:
        level, r, c = heapq.heappop(heap)
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and not seen[nr][nc]:
                seen[nr][nc] = True
                h = heights[nr][nc]
                if h < level:
                    water += level - h
                heapq.heappush(heap, (max(h, level), nr, nc))
    return water


# Minimal interview version
def minimal(hm):
    if not hm or not hm[0]:
        return 0
    R, C = len(hm), len(hm[0])
    h = [(hm[r][c], r, c) for r in range(R) for c in range(C) if r in (0, R - 1) or c in (0, C - 1)]
    seen = {(r, c) for _, r, c in h}
    heapq.heapify(h)
    res = 0
    while h:
        lv, r, c = heapq.heappop(h)
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen:
                seen.add((nr, nc))
                res += max(0, lv - hm[nr][nc])
                heapq.heappush(h, (max(lv, hm[nr][nc]), nr, nc))
    return res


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
