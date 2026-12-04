"""
Exercise 11 — 0-1 BFS: Fewest Walls to Break, Fewest Arrow Changes   [Tier: ◆ Extended]
Chapter 16 · Pattern: deque with appendleft for 0-cost edges · Target time: 20 min

Problem
-------
(a) ``solve(grid)``: a warehouse floor is a list of strings, '.' free and '#' a crate.
A robot walks 4-directionally from the top-left to the bottom-right cell (both free).
Return the minimum number of crates it must remove.

(b) ``min_arrow_changes(grid)``: each cell holds an arrow 'R', 'L', 'D' or 'U'. Following
the arrow out of a cell is free; leaving the cell in any other direction costs 1 (you
change that arrow). Return the minimum cost to get from the top-left to the bottom-right.

Both are shortest paths where every edge weighs 0 or 1.

Examples
--------
>>> solve([".##", "#.#", "##."])
2
>>> solve(["..#", "#..", "##."])
0
>>> min_arrow_changes(["RRR", "LLD", "RRD"])
1

Constraints
-----------
- 1 <= rows, cols <= 300.

Approach ladder
---------------
1. Brute force — plain BFS counting steps: WRONG, it minimises moves, not crates.
   The correct baseline is Dijkstra with heapq on the grid graph: O(RC log RC).
2. Optimal    — 0-1 BFS: a deque instead of a heap. A 0-weight edge pushes the
   neighbour to the FRONT (same distance), a 1-weight edge to the BACK (distance + 1).
   The deque then holds at most two distinct distances, d and d + 1, in order, so it acts
   as a priority queue with O(1) operations. O(V + E) = O(RC).

Hints
-----
- Cost of a move = cost of the cell you ENTER (1 if '#').
- Relax like Dijkstra: only push when ``dist[u] + w < dist[v]``.
- A node may be pushed twice; a stale pop has nothing left to improve, so it is harmless.

Edge cases
----------
- 1x1 grid (answer 0); a free path exists (answer 0); a full wall between corners.

Wrong-but-tempting
------------------
- Marking a cell visited when first pushed (BFS habit): a later 0-cost route is ignored.
- appendleft for 1-cost edges: breaks the deque's sorted order.

Follow-ups
----------
- Weights in a small range 0..k: Dial's algorithm (k + 1 buckets).
- Shortest path with at most k obstacle removals: BFS over (r, c, removals_left).
"""
from __future__ import annotations

import heapq
import math
from collections import deque

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
ARROW = {"R": (0, 1), "L": (0, -1), "D": (1, 0), "U": (-1, 0)}


def plain_bfs_wrong(grid: list[str]) -> int:
    """WRONG: walls on the fewest-steps path, not the fewest walls."""
    rows, cols = len(grid), len(grid[0])
    walls = {(0, 0): 0}
    q = deque([(0, 0)])
    while q:
        r, c = q.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in walls:
                walls[(nr, nc)] = walls[(r, c)] + (grid[nr][nc] == "#")
                q.append((nr, nc))
    return walls[(rows - 1, cols - 1)]


def dijkstra_grid(grid: list[str]) -> int:
    """Correct baseline: heap Dijkstra. O(RC log RC)."""
    rows, cols = len(grid), len(grid[0])
    dist = [[math.inf] * cols for _ in range(rows)]
    dist[0][0] = 0
    heap = [(0, 0, 0)]
    while heap:
        d, r, c = heapq.heappop(heap)
        if d > dist[r][c]:
            continue
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                nd = d + (grid[nr][nc] == "#")
                if nd < dist[nr][nc]:
                    dist[nr][nc] = nd
                    heapq.heappush(heap, (nd, nr, nc))
    return dist[-1][-1]


def zero_one_bfs(rows: int, cols: int, cost) -> list[list[float]]:
    """Generic grid 0-1 BFS from (0, 0); cost(r, c, nr, nc) returns 0 or 1. O(RC)."""
    dist = [[math.inf] * cols for _ in range(rows)]
    dist[0][0] = 0
    dq = deque([(0, 0)])
    while dq:
        r, c = dq.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                w = cost(r, c, nr, nc)
                if dist[r][c] + w < dist[nr][nc]:
                    dist[nr][nc] = dist[r][c] + w
                    if w == 0:
                        dq.appendleft((nr, nc))     # same distance: front
                    else:
                        dq.append((nr, nc))         # distance + 1: back
    return dist


def solve(grid: list[str]) -> int:
    """Fewest crates to remove. 0-1 BFS, O(RC)."""
    rows, cols = len(grid), len(grid[0])
    dist = zero_one_bfs(rows, cols, lambda r, c, nr, nc: int(grid[nr][nc] == "#"))
    return dist[-1][-1]


def min_arrow_changes(grid: list[str]) -> int:
    rows, cols = len(grid), len(grid[0])
    dist = zero_one_bfs(rows, cols,
                        lambda r, c, nr, nc: int(ARROW[grid[r][c]] != (nr - r, nc - c)))
    return dist[-1][-1]


def main() -> None:
    floor = [".#...", "##.#.", "..##.", "#.###", "###.."]
    print("floor:")
    for row in floor:
        print("  " + row)
    print("0-1 BFS =", solve(floor), "| dijkstra =", dijkstra_grid(floor),
          "| plain BFS (wrong) =", plain_bfs_wrong(floor))
    snake = ["...", "##.", "#..", "#.#", "..."]
    print("snake", snake, "-> 0-1 BFS =", solve(snake), "| plain BFS (wrong) =", plain_bfs_wrong(snake))
    for g in [[".##", "#.#", "##."], ["..#", "#..", "##."], ["."], [".####."]]:
        print(f"{g!s:<26} -> {solve(g)}")
    for arrows in [["RRR", "LLD", "RRD"], ["RRRR", "LLLL", "RRRR", "LLLL"], ["R"]]:
        print("arrows", arrows, "->", min_arrow_changes(arrows))


if __name__ == "__main__":
    main()
