"""
Exercise 02 — Connected Components (DFS)                [Tier: ★ Core]
Chapter 16 · Pattern: DFS recursive + iterative · Target time: 15 min

Problem
-------
An undirected graph has ``n`` nodes labelled 0..n-1 and a list of edges. Return its
connected components as a list of sorted node lists, the list itself sorted by
smallest member. Also provide ``count_components(n, edges)``.

Examples
--------
>>> solve(5, [(0, 1), (1, 2), (3, 4)])
[[0, 1, 2], [3, 4]]
>>> count_components(3, [])
3

Constraints
-----------
- 0 <= n <= 10**5, 0 <= len(edges) <= 2 * 10**5. Self-loops and duplicate edges allowed.

Hints
-----
- Build an adjacency list first.
- Mark a node seen when you PUSH it (or when you pop it and skip if seen) — be consistent.
- Outer loop over all nodes so isolated nodes become their own component.

Follow-ups
----------
- Number of provinces given an adjacency matrix.
- Edges arrive one at a time and you must report the count after each: Union-Find.
- Largest component size; component of a given node only.
"""
from __future__ import annotations

import sys
from collections import deque


def _adj(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


def brute_force(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    """Reachable set from every node, then dedupe. O(V * (V + E))."""
    raise NotImplementedError("TODO")


def dfs_recursive(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    """O(V + E) but limited by the recursion depth."""
    raise NotImplementedError("TODO")


def solve(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    """Iterative DFS with an explicit stack. O(V + E) time and space."""
    raise NotImplementedError("TODO")


def count_components(n: int, edges: list[tuple[int, int]]) -> int:
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [
        (5, [(0, 1), (1, 2), (3, 4)]),
        (6, [(0, 1), (2, 3), (3, 4), (4, 2)]),
        (3, []),
        (1, [(0, 0)]),
        (0, []),
    ]
    for n, edges in cases:
        comps = solve(n, edges)
        same = comps == brute_force(n, edges) == dfs_recursive(n, edges)
        print(f"n={n} edges={edges}\n   components={comps} count={len(comps)} all_rungs_agree={same}")

    # A path of 5000 nodes: recursive DFS exceeds the default recursion limit.
    n = 5000
    path = [(i, i + 1) for i in range(n - 1)]
    print("recursion limit:", sys.getrecursionlimit())
    try:
        dfs_recursive(n, path)
        print("recursive DFS on 5000-node path: ok")
    except RecursionError:
        print("recursive DFS on 5000-node path: RecursionError")
    print("iterative DFS on 5000-node path: count =", count_components(n, path))


if __name__ == "__main__":
    main()
