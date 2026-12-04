"""
Exercise 082 — Best Roots for a Shallow Tree               [Tier: ◆ Extended]
Chapter 45 · Graphs · Intermediate · Pattern: Leaf peeling (topological trimming) · Target time: 25 min

Problem
-------
An undirected tree has `n` nodes labelled 0..n-1 and `n - 1` edges. If you pick a node
as the root, the tree's height is the largest number of edges from that root to any
node. Return, sorted ascending, every node whose choice as root gives the minimum
possible height. (Resembles the well-known "Minimum Height Trees" problem.)

Examples
--------
>>> solve(4, [(1, 0), (1, 2), (1, 3)])
[1]
>>> solve(6, [(3, 0), (3, 1), (3, 2), (3, 4), (5, 4)])
[3, 4]
>>> solve(1, [])
[0]

Constraints
-----------
- 1 <= n <= 2 * 10^4
- The edges always form a tree.

Hidden edge cases
-----------------
- n == 1 (no edges) -> [0]; n == 2 -> [0, 1].
- A path of 2 * 10^4 nodes: the answer is its middle one or two nodes, and a
  recursive DFS for the diameter would overflow the call stack.
- A star: the hub is the only answer.

Hints
-----
1. There are at most two answers: the middle node(s) of any longest path.
2. Repeatedly remove all current leaves at once, like peeling an onion. What is left
   at the end?

Follow-ups
----------
- Return the minimum height itself (number of peeling rounds, plus one if two
  centres remain).
- Weighted edges: centres of the weighted diameter (no longer peel-by-layer).
- A forest: answer per component.

Common wrong answers
--------------------
- Stopping when exactly one node remains, which loops forever or empties the list
  when two centres remain.
- Peeling one leaf at a time instead of a whole layer, which drifts off centre.
- Forgetting n == 1 has no leaves of degree 1 (its degree is 0).
"""
from __future__ import annotations

from collections import deque


def _adj(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:  # keep
    adj: list[list[int]] = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    return adj


def _bfs_dist(adj: list[list[int]], src: int) -> list[int]:  # keep
    dist = [-1] * len(adj)
    dist[src] = 0
    queue = deque([src])
    while queue:
        u = queue.popleft()
        for v in adj[u]:
            if dist[v] < 0:
                dist[v] = dist[u] + 1
                queue.append(v)
    return dist


def brute_force(n: int, edges: list[tuple[int, int]]) -> list[int]:
    """Height from every root by BFS."""
    raise NotImplementedError("TODO")


def diameter_middle(n: int, edges: list[tuple[int, int]]) -> list[int]:
    """Middle node(s) of a longest path, found with two BFS passes."""
    raise NotImplementedError("TODO")


def solve(n: int, edges: list[tuple[int, int]]) -> list[int]:
    """Peel all leaves layer by layer until at most two nodes remain."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(n, edges):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [
        (4, [(1, 0), (1, 2), (1, 3)]),
        (6, [(3, 0), (3, 1), (3, 2), (3, 4), (5, 4)]),
        (1, []),
        (2, [(0, 1)]),
        (5, [(0, 1), (1, 2), (2, 3), (3, 4)]),
    ]
    for n, edges in cases:
        print(f"n={n} edges={edges} -> {solve(n, edges)}")
    path = [(i, i + 1) for i in range(19_999)]
    print(f"path of 20000 nodes -> {solve(20_000, path)}")
    print(f"brute force agrees: {all(brute_force(n, e) == solve(n, e) for n, e in cases)}")
    print(f"diameter middle agrees: {all(diameter_middle(n, e) == solve(n, e) for n, e in cases)}")
    print(f"minimal: {minimal(6, [(3, 0), (3, 1), (3, 2), (3, 4), (5, 4)])}")


if __name__ == "__main__":
    main()
