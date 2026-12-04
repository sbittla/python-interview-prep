"""
Exercise 090 — Shortest Walk Visiting Every Node           [Tier: ○ Reference]
Chapter 45 · Graphs · Advanced · Pattern: Multi-source BFS over (node, bitmask) · Target time: 35 min

Problem
-------
An undirected, connected graph has nodes 0..n-1 given as an adjacency list `graph`.
A walk may start and stop at any node, may reuse nodes and edges, and must visit every
node at least once. Return the fewest edges such a walk needs. (Resembles the
well-known "Shortest Path Visiting All Nodes" problem.)
See also: Chapter 19 ex11 (TSP with bitmask DP) — this twist is unweighted, allows
revisits and has no fixed start, so plain BFS over states replaces the DP.

Examples
--------
>>> solve([[1, 2, 3], [0], [0], [0]])
4
>>> solve([[1], [0, 2, 4], [1, 3, 4], [2], [1, 2]])
4
>>> solve([[]])
0

Constraints
-----------
- 1 <= n <= 12
- The graph is connected, undirected, without self-loops.

Hidden edge cases
-----------------
- n == 1: the answer is 0.
- A star forces revisiting the hub: 2 * (n - 2) edges for n >= 3.
- A path is solved by starting at one end: n - 1 edges, not starting in the middle.

Hints
-----
1. "Where am I" is not enough state: you also need "which nodes have I seen". That is
   a bitmask of n bits, so there are n * 2^n states.
2. Every node is a possible start, so seed the BFS with all (i, 1 << i) at distance 0.
3. The first state popped whose mask is full gives the answer.

Follow-ups
----------
- Must start at node 0 and return to it (closed tour): seed one state, finish at 0.
- Weighted edges: Dijkstra over the same state space, or Held-Karp.
- Visit only a required subset of nodes (mask over the subset only).

Common wrong answers
--------------------
- Visited set keyed by node only, which forbids the revisits the answer needs.
- Starting the BFS from node 0 only.
- Returning when a full mask is pushed but measuring the wrong distance, or counting
  nodes instead of edges.
"""
from __future__ import annotations

from collections import deque
from itertools import permutations


def _all_pairs(graph: list[list[int]]) -> list[list[int]]:  # keep
    n = len(graph)
    dist = []
    for s in range(n):
        d = [-1] * n
        d[s] = 0
        queue = deque([s])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if d[v] < 0:
                    d[v] = d[u] + 1
                    queue.append(v)
        dist.append(d)
    return dist


def brute_force(graph: list[list[int]]) -> int:
    """Try every order of first visits; join consecutive nodes by shortest paths."""
    raise NotImplementedError("TODO")


def held_karp(graph: list[list[int]]) -> int:
    """dp[mask][v]: shortest walk that has seen `mask` and stands at v."""
    raise NotImplementedError("TODO")


def solve(graph: list[list[int]]) -> int:
    """BFS over (node, visited-mask) starting from every node at once."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(graph):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [
        [[1, 2, 3], [0], [0], [0]],
        [[1], [0, 2, 4], [1, 3, 4], [2], [1, 2]],
        [[]],
        [[1], [0, 2], [1, 3], [2]],
        [[1, 2], [0, 2], [0, 1]],
    ]
    for g in cases:
        print(f"{g} -> {solve(g)}")
    n = 12
    star = [list(range(1, n))] + [[0] for _ in range(n - 1)]
    print(f"star with 12 nodes -> {solve(star)}")
    path = [[j for j in (i - 1, i + 1) if 0 <= j < n] for i in range(n)]
    print(f"path with 12 nodes -> {solve(path)}")
    print(f"brute force agrees: {all(brute_force(g) == solve(g) for g in cases)}")
    print(f"Held-Karp agrees: {all(held_karp(g) == solve(g) for g in cases)}")
    print(f"minimal: {minimal(cases[1])}")


if __name__ == "__main__":
    main()
