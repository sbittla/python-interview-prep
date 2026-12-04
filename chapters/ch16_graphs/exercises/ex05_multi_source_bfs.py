"""
Exercise 05 — Multi-Source BFS: Rotting Oranges, Distance to Nearest   [Tier: ★ Core]
Chapter 16 · Pattern: multi-source BFS · Target time: 20 min

Problem
-------
(a) ``solve(grid)``: a grid holds 0 (empty), 1 (fresh orange) and 2 (rotten orange).
Each minute every rotten orange rots its fresh 4-neighbours. Return the minutes until
no fresh orange remains, or -1 if some fresh orange can never rot. 0 if none are fresh.

(b) ``nearest_zero(mat)``: for a 0/1 matrix, return a matrix where each cell holds the
Manhattan-step distance (4-directional moves) to the nearest 0. At least one 0 exists.

Examples
--------
>>> solve([[2, 1, 1], [1, 1, 0], [0, 1, 1]])
4
>>> solve([[2, 1, 1], [0, 1, 1], [1, 0, 1]])
-1
>>> nearest_zero([[0, 0, 0], [0, 1, 0], [1, 1, 1]])
[[0, 0, 0], [0, 1, 0], [1, 2, 1]]

Constraints
-----------
- 1 <= rows, cols <= 200 (part b up to 10**4 cells).

Hints
-----
- Count fresh oranges up front; decrement when one rots; answer -1 if any remain.
- Process the queue level by level to count minutes, or store (r, c, t) tuples.
- For (b), seed the queue with every 0 and treat 1-cells as "unvisited" (dist = -1).

Follow-ups
----------
- Walls and gates (distance from every room to the nearest gate) — same template.
- Shortest distance from all buildings (sum over sources) — NOT multi-source; BFS per building.
- As far from land as possible (max over the multi-source distance map).
"""
from __future__ import annotations

from collections import deque

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def brute_force(grid: list[list[int]]) -> int:
    """Minute-by-minute full-grid simulation. O((RC)^2) worst case."""
    raise NotImplementedError("TODO")


def rot_trace(grid: list[list[int]]) -> list[list[list[int]]]:
    """Multi-source BFS returning a snapshot of the grid after each minute."""
    raise NotImplementedError("TODO")


def solve(grid: list[list[int]]) -> int:
    """One BFS seeded with every rotten orange. O(RC)."""
    raise NotImplementedError("TODO")


def nearest_zero_brute(mat: list[list[int]]) -> list[list[int]]:
    """Separate BFS from every cell to its nearest 0. O((RC)^2)."""
    raise NotImplementedError("TODO")


def nearest_zero(mat: list[list[int]]) -> list[list[int]]:
    """Multi-source BFS from every 0 at once. O(RC)."""
    raise NotImplementedError("TODO")


def show(grid: list[list[int]], symbols: str = ".oX") -> str:
    return "\n".join("  " + " ".join(symbols[v] for v in row) for row in grid)


def main() -> None:
    grid = [[2, 1, 1], [1, 1, 0], [0, 1, 1]]
    print("legend: . empty, o fresh, X rotten")
    for minute, snap in enumerate(rot_trace(grid)):
        print(f"minute {minute}:")
        print(show(snap))
    print("solve =", solve(grid), "| brute =", brute_force(grid))
    for g in [[[2, 1, 1], [0, 1, 1], [1, 0, 1]], [[0, 2]], [[1]], [[2, 2], [1, 1]], [[0]]]:
        print(f"{g!s:<32} -> {solve(g)} (brute {brute_force(g)})")
    mat = [[0, 0, 0], [0, 1, 0], [1, 1, 1]]
    print("nearest_zero:", nearest_zero(mat), "matches brute:", nearest_zero(mat) == nearest_zero_brute(mat))
    mat2 = [[1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 0]]
    print("distance map:")
    for row in nearest_zero(mat2):
        print("  " + " ".join(map(str, row)))


if __name__ == "__main__":
    main()
