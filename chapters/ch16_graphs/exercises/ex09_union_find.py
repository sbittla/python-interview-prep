"""
Exercise 09 — Union-Find (Disjoint Set Union) and Minimum Spanning Tree   [Tier: ★ Core]
Chapter 16 · Pattern: DSU with path compression + union by rank; Kruskal / Prim · Target time: 25 min

Problem
-------
Implement ``DSU(n)`` with ``find(x)``, ``union(a, b) -> bool`` (False if already joined),
``connected(a, b)``, and attribute ``count`` (number of disjoint sets). Use it for:

- ``solve(edges)`` — Redundant Connection: a tree on nodes 1..n had ONE extra edge added;
  return the last edge in input order whose removal leaves a tree.
- ``count_provinces(matrix)`` — number of connected groups in an adjacency matrix.
- ``accounts_merge(accounts)`` — each account is [name, email, ...]; accounts sharing any
  email belong to the same person. Return [name, *sorted emails] per person, sorted.
- ``kruskal(n, edges)`` / ``prim(n, edges)`` — undirected weighted edges (u, v, w) on
  nodes 0..n-1: return the total weight of a minimum spanning tree, or None if the graph
  is disconnected. ``kruskal`` also returns the chosen edges.

Examples
--------
>>> solve([(1, 2), (1, 3), (2, 3)])
(2, 3)
>>> count_provinces([[1, 1, 0], [1, 1, 0], [0, 0, 1]])
2
>>> kruskal(4, [(0, 1, 1), (1, 2, 2), (0, 2, 3), (2, 3, 4)])[0]
7

Constraints
-----------
- n up to 10**5; any sequence of unions and finds.

Hints
-----
- ``parent[i] = i`` initially; a root is its own parent.
- Path halving in a loop avoids recursion: ``parent[x] = parent[parent[x]]``.
- ``union`` returns False when roots are equal — that is the cycle signal.
- Accounts merge: union emails (not accounts); map each email to its first account's name.

Follow-ups
----------
- Number of Islands II (cells added online).
- Dense graph (E ~ V^2) as a matrix: array Prim runs in O(V^2), beating heap Prim and
  Kruskal, which are O(V^2 log V) there.
- Weighted DSU (evaluate division), DSU with parity (online bipartiteness).
- Deletions are NOT supported — mention offline reverse processing.
"""
from __future__ import annotations

import heapq
from collections import defaultdict
from itertools import combinations


class QuickFind:
    """Brute force: label array; union is O(n)."""

    def __init__(self, n: int) -> None:
        self.label = list(range(n))
        self.count = n

    def find(self, x: int) -> int:
        raise NotImplementedError("TODO")

    def union(self, a: int, b: int) -> bool:
        raise NotImplementedError("TODO")


class DSU:
    """Union by rank + path compression (path halving). ~O(α(n)) amortised per op."""

    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.rank = [0] * n
        self.count = n

    def find(self, x: int) -> int:
        raise NotImplementedError("TODO")

    def union(self, a: int, b: int) -> bool:
        raise NotImplementedError("TODO")

    def connected(self, a: int, b: int) -> bool:
        raise NotImplementedError("TODO")


def brute_force(edges: list[tuple[int, int]]) -> tuple[int, int]:
    """Redundant connection by trying to delete each edge (last first) and checking it's a tree."""
    raise NotImplementedError("TODO")


def solve(edges: list[tuple[int, int]]) -> tuple[int, int]:
    """First edge whose endpoints are already connected. O(n α(n))."""
    raise NotImplementedError("TODO")


def count_provinces(matrix: list[list[int]]) -> int:
    raise NotImplementedError("TODO")


def accounts_merge(accounts: list[list[str]]) -> list[list[str]]:
    raise NotImplementedError("TODO")


def mst_brute(n: int, edges: list[tuple[int, int, int]]) -> int | None:
    """Every (n - 1)-edge subset that is a spanning tree; keep the lightest. Tiny n only."""
    raise NotImplementedError("TODO")


def kruskal(n: int, edges: list[tuple[int, int, int]]) -> tuple[int, list[tuple[int, int, int]]] | None:
    """Sort edges, keep those that join two components. O(E log E)."""
    raise NotImplementedError("TODO")


def prim(n: int, edges: list[tuple[int, int, int]]) -> int | None:
    """Grow one tree from node 0 with a heap of crossing edges. O(E log V)."""
    raise NotImplementedError("TODO")


def main() -> None:
    dsu = DSU(6)
    print("start      parent=", dsu.parent, "rank=", dsu.rank, "count=", dsu.count)
    for a, b in [(0, 1), (2, 3), (1, 3), (4, 5), (0, 2)]:
        joined = dsu.union(a, b)
        print(f"union({a},{b}) {'joined ' if joined else 'already'} parent={dsu.parent} rank={dsu.rank} count={dsu.count}")
    print("connected(0,3):", dsu.connected(0, 3), "| connected(0,4):", dsu.connected(0, 4))

    # Without union by rank, a chain forms; path compression flattens it on the first find.
    chain = DSU(5)
    chain.parent = [0, 0, 1, 2, 3]          # hand-built chain 4 -> 3 -> 2 -> 1 -> 0
    print("chain before find(4):", chain.parent)
    chain.find(4)
    print("chain after  find(4):", chain.parent, "(path halving)")

    for edges in [[(1, 2), (1, 3), (2, 3)], [(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)]]:
        print(f"redundant {edges}: {solve(edges)} (brute {brute_force(edges)})")
    print("provinces:", count_provinces([[1, 1, 0], [1, 1, 0], [0, 0, 1]]))
    accounts = [
        ["Ann", "a@x", "a2@x"], ["Bob", "b@x"], ["Ann", "a3@x", "a@x"], ["Ann", "solo@x"],
    ]
    for row in accounts_merge(accounts):
        print("merged:", row)

    #   0 --1-- 1          MST picks 1, 2, 4 (total 7); edge 0-2 (3) would close a cycle.
    #    \      |
    #     3     2
    #      \    |
    #        2 --4-- 3
    g = [(0, 1, 1), (1, 2, 2), (0, 2, 3), (2, 3, 4)]
    print("kruskal:", kruskal(4, g), "| prim:", prim(4, g), "| brute:", mst_brute(4, g))
    print("disconnected:", kruskal(4, [(0, 1, 1), (2, 3, 1)]), prim(4, [(0, 1, 1), (2, 3, 1)]))


if __name__ == "__main__":
    main()
