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

Approach ladder
---------------
1. Brute force — BFS from every node to get its height, keep the minimum.
   O(n^2) time, O(n) space. 4 * 10^8 steps at the upper limit: too slow.
2. Diameter — BFS from any node to the farthest u, BFS from u to the farthest v,
   return the middle of the u..v path. O(n) time; correct but fiddly to get the
   two-middle case right.
3. Optimal — leaf peeling: put all degree-1 nodes in a layer, remove the layer and
   decrement neighbours' degrees, repeat until at most two nodes remain. O(n) time,
   O(n) space. We move up because it is short, iterative and has no parity cases.

Complexity
----------
Optimal: O(n) time, O(n) space.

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
    adj = _adj(n, edges)
    heights = [max(_bfs_dist(adj, r)) for r in range(n)]
    best = min(heights)
    return [r for r in range(n) if heights[r] == best]


def diameter_middle(n: int, edges: list[tuple[int, int]]) -> list[int]:
    """Middle node(s) of a longest path, found with two BFS passes."""
    adj = _adj(n, edges)
    d0 = _bfs_dist(adj, 0)
    u = d0.index(max(d0))
    du = _bfs_dist(adj, u)
    v = du.index(max(du))
    dv = _bfs_dist(adj, v)
    length = du[v]
    # Nodes on the u..v path satisfy du + dv == length; pick those at the centre.
    mids = {length // 2, (length + 1) // 2}
    return sorted(x for x in range(n) if du[x] + dv[x] == length and du[x] in mids)


def solve(n: int, edges: list[tuple[int, int]]) -> list[int]:
    """Peel all leaves layer by layer until at most two nodes remain."""
    if n <= 2:
        return list(range(n))
    adj = _adj(n, edges)
    degree = [len(a) for a in adj]
    layer = [x for x in range(n) if degree[x] == 1]
    remaining = n
    while remaining > 2:
        remaining -= len(layer)
        nxt = []
        for leaf in layer:
            for nb in adj[leaf]:
                degree[nb] -= 1
                if degree[nb] == 1:
                    nxt.append(nb)
        layer = nxt
    return sorted(layer)


# Minimal interview version
def minimal(n, edges):
    if n <= 2:
        return list(range(n))
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    leaves = [i for i in range(n) if len(adj[i]) == 1]
    while n > 2:
        n -= len(leaves)
        new = []
        for leaf in leaves:
            nb = adj[leaf].pop()
            adj[nb].remove(leaf)
            if len(adj[nb]) == 1:
                new.append(nb)
        leaves = new
    return sorted(leaves)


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
