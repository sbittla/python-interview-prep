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

Approach ladder
---------------
1. Brute force — all-pairs shortest distances (BFS from each node), then try every
   order of first visits and sum consecutive distances. O(n! * n) time. Fine to n = 8.
2. Held-Karp DP — dp[mask][v] = shortest walk covering mask ending at v, using the
   all-pairs distances. O(2^n * n^2) time, O(2^n * n) space.
3. Optimal — multi-source BFS over (node, mask) on the original edges. O(2^n * E)
   time, O(2^n * n) space, no distance matrix and no permutations. We move up because
   it is shorter to write and every edge costs 1, which is exactly BFS's case.

Complexity
----------
Optimal: O(2^n * (n + E)) time, O(2^n * n) space.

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
    dist = _all_pairs(graph)
    best = None
    for order in permutations(range(len(graph))):
        total = sum(dist[a][b] for a, b in zip(order, order[1:]))
        best = total if best is None else min(best, total)
    return best


def held_karp(graph: list[list[int]]) -> int:
    """dp[mask][v]: shortest walk that has seen `mask` and stands at v."""
    n = len(graph)
    dist = _all_pairs(graph)
    full = (1 << n) - 1
    inf = float("inf")
    dp = [[inf] * n for _ in range(1 << n)]
    for v in range(n):
        dp[1 << v][v] = 0
    for mask in range(1 << n):
        for v in range(n):
            cur = dp[mask][v]
            if cur == inf:
                continue
            for w in range(n):
                if not mask >> w & 1:
                    nm = mask | 1 << w
                    if cur + dist[v][w] < dp[nm][w]:
                        dp[nm][w] = cur + dist[v][w]
    return int(min(dp[full]))


def solve(graph: list[list[int]]) -> int:
    """BFS over (node, visited-mask) starting from every node at once."""
    n = len(graph)
    full = (1 << n) - 1
    seen = [[False] * (1 << n) for _ in range(n)]
    queue = deque()
    for v in range(n):
        seen[v][1 << v] = True
        queue.append((v, 1 << v, 0))
    while queue:
        u, mask, d = queue.popleft()
        if mask == full:
            return d
        for v in graph[u]:
            nm = mask | 1 << v
            if not seen[v][nm]:
                seen[v][nm] = True
                queue.append((v, nm, d + 1))
    raise AssertionError("graph must be connected")


# Minimal interview version
def minimal(graph):
    n = len(graph)
    full = (1 << n) - 1
    q = deque((i, 1 << i) for i in range(n))
    seen = set(q)
    d = 0
    while q:
        for _ in range(len(q)):
            u, m = q.popleft()
            if m == full:
                return d
            for v in graph[u]:
                s = (v, m | 1 << v)
                if s not in seen:
                    seen.add(s)
                    q.append(s)
        d += 1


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
