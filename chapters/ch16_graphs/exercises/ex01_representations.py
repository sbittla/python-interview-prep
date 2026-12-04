"""
Exercise 01 — Graph Representations                     [Tier: ★ Core]
Chapter 16 · Pattern: build adjacency list / matrix / implicit grid · Target time: 10 min

Problem
-------
Graphs arrive in interviews in four shapes: an edge list, an adjacency list, an
adjacency matrix, or an implicit grid where cells are nodes. Write converters:

- ``to_adj_list(n, edges, directed=False)`` -> dict node -> sorted neighbour list
  (every node 0..n-1 present, even if isolated).
- ``to_matrix(n, edges, directed=False)`` -> n x n list of 0/1.
- ``matrix_to_edges(matrix, directed=False)`` -> sorted edge list (u < v when undirected).
- ``grid_neighbors(grid, r, c)`` -> in-bounds 4-directional neighbours, in the
  fixed order up, down, left, right.

Examples
--------
>>> to_adj_list(4, [(0, 1), (1, 2)])
{0: [1], 1: [0, 2], 2: [1], 3: []}
>>> grid_neighbors(["ab", "cd"], 0, 0)
[(1, 0), (0, 1)]

Constraints
-----------
- 0 <= n <= 10**4, edges are pairs of ints in [0, n).
- Grid is a list of equal-length strings or lists.

Hints
-----
- Undirected edge (u, v) must be added in both directions.
- Initialise every node so isolated vertices are not lost.
- Keep a DIRS constant for grids and bounds-check with 0 <= nr < rows.

Follow-ups
----------
- Weighted edges: store (neighbour, weight) tuples.
- Very sparse huge graph given as a function: never materialise it (implicit graph).
- 8-directional grids, knight moves: just change DIRS.
"""
from __future__ import annotations

from collections import defaultdict

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # up, down, left, right


def has_edge_scan(edges: list[tuple[int, int]], u: int, v: int, directed: bool = False) -> bool:
    """Brute force: O(E) scan of the edge list per query."""
    raise NotImplementedError("TODO")


def to_matrix(n: int, edges: list[tuple[int, int]], directed: bool = False) -> list[list[int]]:
    """O(V^2) memory, O(1) edge query."""
    raise NotImplementedError("TODO")


def matrix_to_edges(matrix: list[list[int]], directed: bool = False) -> list[tuple[int, int]]:
    raise NotImplementedError("TODO")


def to_adj_list(n: int, edges: list[tuple[int, int]], directed: bool = False) -> dict[int, list[int]]:
    """O(V + E): the default representation for traversal."""
    raise NotImplementedError("TODO")


def grid_neighbors(grid, r: int, c: int) -> list[tuple[int, int]]:
    raise NotImplementedError("TODO")


def solve(n: int, edges: list[tuple[int, int]], directed: bool = False) -> dict[int, list[int]]:
    raise NotImplementedError("TODO")


def main() -> None:
    n, edges = 5, [(0, 1), (0, 2), (1, 2), (2, 3)]
    print("edge list   :", edges, "(node 4 is isolated)")
    print("adj list    :", to_adj_list(n, edges))
    print("directed    :", to_adj_list(n, edges, directed=True))
    print("matrix:")
    print("     " + " ".join(str(c) for c in range(n)))
    for i, row in enumerate(to_matrix(n, edges)):
        print(f"  {i} [" + " ".join(map(str, row)) + "]")
    print("matrix -> edges:", matrix_to_edges(to_matrix(n, edges)))
    print("has_edge_scan(2, 1):", has_edge_scan(edges, 2, 1), "| directed:", has_edge_scan(edges, 2, 1, True))
    grid = ["S.#", "..#", "#.E"]
    print("grid:")
    for row in grid:
        print("  " + row)
    for cell in [(0, 0), (1, 1), (2, 2)]:
        print(f"neighbours of {cell}: {grid_neighbors(grid, *cell)}")
    print("empty graph:", to_adj_list(0, []))


if __name__ == "__main__":
    main()
