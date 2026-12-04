"""
Exercise 085 — Shortest Routes With Alternating Lines      [Tier: ◆ Extended]
Chapter 45 · Graphs · Intermediate · Pattern: BFS over (node, state) · Target time: 20 min

Problem
-------
A transit map has stations 0..n-1 and two kinds of one-way links: `red` and `blue`,
each a list of `(u, v)` pairs. A valid route from station 0 must alternate colours:
no two consecutive links may have the same colour (either colour may come first).
Return a list `dist` where `dist[i]` is the fewest links on a valid route from 0 to i,
or -1 if none exists. `dist[0]` is 0. (Resembles the well-known "Shortest Path with
Alternating Colors" problem.)

Examples
--------
>>> solve(3, [(0, 1), (1, 2)], [])
[0, 1, -1]
>>> solve(3, [(0, 1)], [(1, 2)])
[0, 1, 2]
>>> solve(3, [(0, 1)], [(2, 1)])
[0, 1, -1]

Constraints
-----------
- 1 <= n <= 10^4
- 0 <= len(red), len(blue) <= 4 * 10^4; self-loops and parallel links allowed.

Hidden edge cases
-----------------
- A station reachable only by an odd-length route that ends in the "wrong" colour
  is still reachable; each station can be reached in two states.
- Self-loops of one colour let you "change parity": 0 -red-> 0 -blue-> 1.
- Marking a station visited regardless of arrival colour hides longer-but-necessary
  routes.

Hints
-----
1. Where you can go next depends on the colour you arrived with, so the true BFS node
   is (station, last colour).
2. Seed the queue with (0, red) and (0, blue) at distance 0.

Approach ladder
---------------
1. Brute force — expand layer by layer: the set of states reachable with exactly L
   links, for L = 0..2n, recording the first L each station appears. O(n * (n + e))
   time since layers are recomputed without a visited set.
2. Optimal — BFS on the 2n states (station, colour) with a visited set. Each state and
   each link is processed once. O(n + e) time and space. We move up because states
   are never revisited.

Complexity
----------
Optimal: O(n + e) time, O(n + e) space.

Follow-ups
----------
- Three or more colours with "no two consecutive equal" — same state trick.
- Links have weights: Dijkstra over (station, colour).
- Must start with red: seed only (0, blue) as the "previous" colour.

Common wrong answers
--------------------
- Visited array indexed by station only.
- Seeding only one starting colour.
- Returning distances to states instead of the minimum over both colours per station.
"""
from __future__ import annotations

from collections import deque

RED, BLUE = 0, 1


def _adj(n: int, red: list[tuple[int, int]], blue: list[tuple[int, int]]) -> list[list[list[int]]]:  # keep
    adj: list[list[list[int]]] = [[[] for _ in range(n)], [[] for _ in range(n)]]
    for u, v in red:
        adj[RED][u].append(v)
    for u, v in blue:
        adj[BLUE][u].append(v)
    return adj


def brute_force(n: int, red: list[tuple[int, int]], blue: list[tuple[int, int]]) -> list[int]:
    """Layer-by-layer expansion of reachable (station, last colour) states."""
    adj = _adj(n, red, blue)
    dist = [-1] * n
    layer = {(0, RED), (0, BLUE)}
    for length in range(2 * n + 1):
        for station, _ in layer:
            if dist[station] == -1:
                dist[station] = length
        layer = {(v, 1 - last) for station, last in layer for v in adj[1 - last][station]}
        if not layer:
            break
    return dist


def solve(n: int, red: list[tuple[int, int]], blue: list[tuple[int, int]]) -> list[int]:
    """BFS over (station, colour of the link used to arrive)."""
    adj = _adj(n, red, blue)
    dist = [-1] * n
    dist[0] = 0
    seen = [[False] * n, [False] * n]
    seen[RED][0] = seen[BLUE][0] = True
    queue = deque([(0, RED, 0), (0, BLUE, 0)])
    while queue:
        u, last, d = queue.popleft()
        nxt_colour = 1 - last
        for v in adj[nxt_colour][u]:
            if not seen[nxt_colour][v]:
                seen[nxt_colour][v] = True
                if dist[v] == -1:
                    dist[v] = d + 1
                queue.append((v, nxt_colour, d + 1))
    return dist


# Minimal interview version
def minimal(n, red, blue):
    g = [[[] for _ in range(n)] for _ in range(2)]
    for c, es in enumerate((red, blue)):
        for u, v in es:
            g[c][u].append(v)
    res = [-1] * n
    seen = {(0, 0), (0, 1)}
    q = deque([(0, 0, 0), (0, 1, 0)])
    while q:
        u, c, d = q.popleft()
        if res[u] == -1:
            res[u] = d
        for v in g[1 - c][u]:
            if (v, 1 - c) not in seen:
                seen.add((v, 1 - c))
                q.append((v, 1 - c, d + 1))
    return res


def main() -> None:
    cases = [
        (3, [(0, 1), (1, 2)], []),
        (3, [(0, 1)], [(1, 2)]),
        (3, [(0, 1)], [(2, 1)]),
        (2, [(0, 0)], [(0, 1)]),
        (5, [(0, 1), (1, 2), (2, 3), (3, 4)], [(1, 2), (2, 3), (3, 1)]),
        (1, [], []),
    ]
    for n, red, blue in cases:
        print(f"n={n} red={red} blue={blue} -> {solve(n, red, blue)}")
    big = 10_000
    red = [(i, i + 1) for i in range(0, big - 1, 2)]
    blue = [(i, i + 1) for i in range(1, big - 1, 2)]
    print(f"alternating line of {big}: last station at {solve(big, red, blue)[-1]}")
    print(f"brute force agrees: {all(brute_force(*c) == solve(*c) for c in cases)}")
    print(f"minimal: {minimal(3, [(0, 1)], [(1, 2)])}")


if __name__ == "__main__":
    main()
