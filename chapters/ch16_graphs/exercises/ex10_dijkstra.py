"""
Exercise 10 — Weighted Shortest Paths: Dijkstra, Bellman-Ford, Floyd-Warshall   [Tier: ★ Core]
Chapter 16 · Pattern: Dijkstra with heapq; edge relaxation · Target time: 25 min

Problem
-------
A directed graph has nodes 0..n-1 and weighted edges (u, v, w).

- ``solve(n, edges, src)`` -> list of shortest distances from ``src`` (``math.inf`` if
  unreachable). All weights are >= 0.
- ``shortest_path(n, edges, src, dst)`` -> (distance, node list); (inf, []) if unreachable.
- ``network_delay(times, n, k)``: nodes are 1..n, a signal starts at k; return the time
  until every node has received it, or -1 if some node never does.
- ``cheapest_within_k(n, flights, src, dst, k)``: cheapest price from src to dst using at
  most k intermediate stops, or -1.
- ``bellman_ford`` (negative weights allowed; None if a negative cycle is reachable) and
  ``floyd_warshall`` (all pairs) are the reference algorithms.

Examples
--------
>>> solve(4, [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1)], 0)
[0, 3, 1, 4]
>>> network_delay([(2, 1, 1), (2, 3, 1), (3, 4, 1)], 4, 2)
2
>>> cheapest_within_k(3, [(0, 1, 100), (1, 2, 100), (0, 2, 500)], 0, 2, 0)
500

Constraints
-----------
- 1 <= n <= 10**4, 0 <= E <= 10**5, 0 <= w <= 10**4 for Dijkstra.
- Parallel edges allowed; self-loops allowed.

Hints
-----
- ``heapq`` has no decrease-key; push a new pair and skip ``d > dist[u]`` on pop.
- Store parents when relaxing to rebuild the path.
- k stops = at most k + 1 edges: run k + 1 Bellman-Ford rounds over a COPY of the
  previous round's distances, or one edge can be used several times in a round.

Edge cases
----------
- src == dst; unreachable nodes; zero-weight edges; parallel edges with different weights.

Wrong-but-tempting
------------------
- Plain BFS on weighted edges: fewest edges is not lowest cost.
- A "finalised" set plus negative edges: Dijkstra commits to a node too early.
- Marking a node visited when PUSHED (BFS habit): a cheaper path found later is ignored.
- k-stops Dijkstra that keeps only the best cost per node: a cheaper path with too many
  stops can hide a slightly dearer one that fits the limit.

Follow-ups
----------
- Path with maximum probability (multiply, use a max-heap of -prob).
- Minimum effort path on a grid (cost = max edge, not sum): same heap template.
- A* search: Dijkstra plus an admissible heuristic in the priority.
"""
from __future__ import annotations

import heapq
import math


def _adj(n: int, edges: list[tuple[int, int, float]]) -> list[list[tuple[int, float]]]:
    adj: list[list[tuple[int, float]]] = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    return adj


def bellman_ford(n: int, edges: list[tuple[int, int, float]], src: int) -> list[float] | None:
    """Relax all edges up to V - 1 times. O(V E). None if a negative cycle is reachable."""
    raise NotImplementedError("TODO")


def dijkstra_dense(n: int, edges: list[tuple[int, int, float]], src: int) -> list[float]:
    """Array Dijkstra: linear scan for the closest unfinished node. O(V^2 + E)."""
    raise NotImplementedError("TODO")


def solve(n: int, edges: list[tuple[int, int, float]], src: int) -> list[float]:
    """Heap Dijkstra, lazy deletion. O((V + E) log E); log E <= 2 log V without parallel edges."""
    raise NotImplementedError("TODO")


def shortest_path(n: int, edges: list[tuple[int, int, float]], src: int, dst: int) -> tuple[float, list[int]]:
    raise NotImplementedError("TODO")


def network_delay(times: list[tuple[int, int, int]], n: int, k: int) -> int:
    raise NotImplementedError("TODO")


def cheapest_within_k(n: int, flights: list[tuple[int, int, int]], src: int, dst: int, k: int) -> int:
    """k + 1 rounds of Bellman-Ford, each reading the previous round's copy. O(k E)."""
    raise NotImplementedError("TODO")


def floyd_warshall(n: int, edges: list[tuple[int, int, float]]) -> list[list[float]]:
    """All-pairs shortest paths. dist[i][j] via intermediates 0..k. O(V^3) time, O(V^2) space."""
    raise NotImplementedError("TODO")


def main() -> None:
    #      4          1
    #  0 -----> 1 ------> 3
    #  |        ^
    #  1        | 2
    #  +------> 2
    n, edges = 4, [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1)]
    print("heap dijkstra :", solve(n, edges, 0))
    print("dense dijkstra:", dijkstra_dense(n, edges, 0))
    print("bellman-ford  :", bellman_ford(n, edges, 0))
    print("path 0->3     :", shortest_path(n, edges, 0, 3))
    print("unreachable   :", shortest_path(5, edges, 0, 4))
    print("floyd-warshall:")
    for row in floyd_warshall(n, edges):
        print("   ", row)

    neg = [(0, 1, 2), (0, 2, 5), (2, 1, -4), (1, 3, 1)]
    print("negative edge, dense dijkstra:", dijkstra_dense(4, neg, 0), "(wrong)")
    print("negative edge, bellman-ford  :", bellman_ford(4, neg, 0))
    print("negative cycle               :", bellman_ford(3, [(0, 1, 1), (1, 2, -2), (2, 1, 1)], 0))

    print("network_delay:", network_delay([(2, 1, 1), (2, 3, 1), (3, 4, 1)], 4, 2),
          network_delay([(1, 2, 1)], 2, 2))
    flights = [(0, 1, 100), (1, 2, 100), (2, 3, 100), (0, 2, 500), (1, 3, 600)]
    for k in range(3):
        print(f"cheapest 0->3 with <= {k} stops:", cheapest_within_k(4, flights, 0, 3, k))


if __name__ == "__main__":
    main()
