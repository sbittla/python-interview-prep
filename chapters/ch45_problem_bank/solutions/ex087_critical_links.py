"""
Exercise 087 — Critical Network Links (Bridges)            [Tier: ◆ Extended]
Chapter 45 · Graphs · Advanced · Pattern: Tarjan low-link, iterative DFS · Target time: 35 min

Problem
-------
A network has servers 0..n-1 joined by undirected cables `links` (pairs `(a, b)`).
Two servers may be joined by more than one cable. A cable is critical if removing
just that one cable increases the number of connected groups of servers. Return all
critical cables as `(min(a, b), max(a, b))` tuples, sorted ascending. (Resembles the
well-known "Critical Connections in a Network" problem, with the twist that parallel
cables are allowed and are never critical.)

Examples
--------
>>> solve(4, [(0, 1), (1, 2), (2, 0), (1, 3)])
[(1, 3)]
>>> solve(2, [(0, 1)])
[(0, 1)]
>>> solve(2, [(0, 1), (1, 0)])
[]

Constraints
-----------
- 1 <= n <= 10^5
- 0 <= len(links) <= 10^5; no self-loops; the graph may be disconnected.

Hidden edge cases
-----------------
- Parallel cables between the same pair: neither is critical. Skipping "the parent
  node" (instead of "the parent cable") gets this wrong.
- Disconnected input: run the search from every unvisited server.
- A path of 10^5 servers: every cable is critical and a recursive DFS overflows.

Hints
-----
1. In a DFS tree, cable (parent, child) is critical exactly when nothing in child's
   subtree has a back cable reaching parent or above.
2. Track `disc[u]` (discovery time) and `low[u]` (earliest discovery time reachable
   from u's subtree using at most one back cable). The test is low[child] > disc[parent].
3. Identify the cable you arrived by by its index, not by the parent's label.

Approach ladder
---------------
1. Brute force — remove each cable in turn and count components. O(E * (V + E))
   time, O(V + E) space. 10^10 steps at the limits.
2. Optimal — one DFS computing discovery times and low-links (Tarjan), written with
   an explicit stack of (node, arriving cable id, neighbour iterator). O(V + E) time,
   O(V + E) space. We move up because every cable is inspected twice in total.

Complexity
----------
Optimal: O(V + E) time, O(V + E) space.

Follow-ups
----------
- Articulation points (critical servers): low[child] >= disc[u], root needs two
  DFS children.
- 2-edge-connected components: delete the bridges and label what remains.
- Online version: bridges under cable insertions (union-find on a bridge tree).

Common wrong answers
--------------------
- Using `low[child] >= disc[parent]` (that is the articulation-point test).
- Skipping the parent node rather than the parent cable, so parallel cables are
  wrongly reported as critical.
- Updating low[u] with low[v] for a back cable instead of disc[v].
- Recursive DFS that hits RecursionError on long paths.
"""
from __future__ import annotations


def _components(n: int, links: list[tuple[int, int]], skip: int) -> int:  # keep
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    count = n
    for i, (a, b) in enumerate(links):
        if i != skip:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                count -= 1
    return count


def brute_force(n: int, links: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Remove each cable and recount components with union-find."""
    base = _components(n, links, -1)
    out = {(min(a, b), max(a, b)) for i, (a, b) in enumerate(links) if _components(n, links, i) > base}
    return sorted(out)


def solve(n: int, links: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Iterative Tarjan bridge finding; the arriving cable is identified by its index."""
    adj: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for i, (a, b) in enumerate(links):
        adj[a].append((b, i))
        adj[b].append((a, i))
    disc = [-1] * n
    low = [0] * n
    timer = 0
    bridges = []
    for root in range(n):
        if disc[root] != -1:
            continue
        disc[root] = low[root] = timer
        timer += 1
        stack = [(root, -1, iter(adj[root]))]
        while stack:
            u, via, it = stack[-1]
            advanced = False
            for v, cable in it:
                if cable == via:
                    continue
                if disc[v] == -1:
                    disc[v] = low[v] = timer
                    timer += 1
                    stack.append((v, cable, iter(adj[v])))
                    advanced = True
                    break
                low[u] = min(low[u], disc[v])  # back cable
            if advanced:
                continue
            stack.pop()
            if stack:
                p = stack[-1][0]
                low[p] = min(low[p], low[u])
                if low[u] > disc[p]:
                    bridges.append((min(p, u), max(p, u)))
    return sorted(bridges)


# Minimal interview version
def minimal(n, links):
    g = [[] for _ in range(n)]
    for i, (a, b) in enumerate(links):
        g[a].append((b, i))
        g[b].append((a, i))
    disc, low, t, res = [-1] * n, [0] * n, 0, []
    for r in range(n):
        if disc[r] >= 0:
            continue
        disc[r] = low[r] = t
        t += 1
        st = [(r, -1, 0)]
        while st:
            u, pe, i = st.pop()
            if i < len(g[u]):
                st.append((u, pe, i + 1))
                v, e = g[u][i]
                if e == pe:
                    continue
                if disc[v] < 0:
                    disc[v] = low[v] = t
                    t += 1
                    st.append((v, e, 0))
                else:
                    low[u] = min(low[u], disc[v])
            elif st:
                p = st[-1][0]
                low[p] = min(low[p], low[u])
                if low[u] > disc[p]:
                    res.append((min(p, u), max(p, u)))
    return sorted(res)


def main() -> None:
    cases = [
        (4, [(0, 1), (1, 2), (2, 0), (1, 3)]),
        (2, [(0, 1)]),
        (2, [(0, 1), (1, 0)]),
        (6, [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 5), (5, 3)]),
        (5, [(0, 1), (2, 3)]),
        (1, []),
    ]
    for n, links in cases:
        print(f"n={n} links={links} -> {solve(n, links)}")
    big = 100_000
    path = [(i, i + 1) for i in range(big - 1)]
    print(f"path of {big} servers: {len(solve(big, path))} critical cables")
    ring = path + [(big - 1, 0)]
    print(f"ring of {big} servers: {len(solve(big, ring))} critical cables")
    print(f"brute force agrees: {all(brute_force(n, l) == solve(n, l) for n, l in cases)}")
    print(f"minimal: {minimal(4, [(0, 1), (1, 2), (2, 0), (1, 3)])}")


if __name__ == "__main__":
    main()
