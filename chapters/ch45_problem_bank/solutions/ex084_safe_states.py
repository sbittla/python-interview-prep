"""
Exercise 084 — Nodes That Always Terminate                 [Tier: ◆ Extended]
Chapter 45 · Graphs · Intermediate · Pattern: Reverse-graph Kahn / three-colour DFS · Target time: 25 min

Problem
-------
A directed graph has nodes 0..n-1; `graph[u]` lists the targets of u's outgoing edges.
A node with no outgoing edges is terminal. A node is safe if EVERY walk that starts
there eventually reaches a terminal node, i.e. no walk from it can loop forever.
Return all safe nodes in ascending order. (Resembles the well-known "Find Eventual
Safe States" problem.)
See also: Chapter 16 ex07 (cycle detection) — this twist classifies every node by
whether it can reach a cycle.

Examples
--------
>>> solve([[1, 2], [2, 3], [5], [0], [5], [], []])
[2, 4, 5, 6]
>>> solve([[0]])
[]
>>> solve([[], [0, 2], [3], []])
[0, 1, 2, 3]

Constraints
-----------
- 1 <= n <= 10^4
- 0 <= total edges <= 4 * 10^4; self-loops and duplicate edges may appear.

Hidden edge cases
-----------------
- A self-loop makes its node (and everything that can reach it) unsafe.
- A node whose edges all lead to safe nodes is safe even if a cycle exists elsewhere.
- A chain of 10^4 nodes: recursive DFS overflows the default recursion limit.

Hints
-----
1. A node is safe exactly when all of its successors are safe. Terminal nodes are the
   base case.
2. That is a topological sort run backwards: reverse every edge and peel nodes whose
   out-degree drops to zero.

Approach ladder
---------------
1. Brute force — for each node, collect everything reachable from it and check that
   sub-graph for a cycle. O(n * (n + e)) time, O(n + e) space.
2. Three-colour DFS — white/grey/black; a node is unsafe if the DFS finds a grey node
   below it. O(n + e) time, but naturally recursive; it must be written with an
   explicit stack for deep graphs.
3. Optimal — reverse-graph Kahn: count each node's out-degree, start a queue with the
   terminal nodes, and when a node is confirmed safe decrement the out-degree of
   every node pointing at it. O(n + e) time and space, no recursion at all.

Complexity
----------
Optimal: O(n + e) time, O(n + e) space.

Follow-ups
----------
- Return the nodes that lie ON a cycle (not just those that can reach one).
- Edges arrive one at a time: which nodes can lose safety?
- Dependency resolver: report which package causes a cycle.

Common wrong answers
--------------------
- Marking a node safe because SOME path terminates (it needs all of them).
- Using one plain visited set: meeting a node finished on an earlier branch looks
  like a cycle, so safe nodes get flagged unsafe. You need "in progress" and "done"
  as separate states.
- Forgetting that duplicate edges must each decrement the out-degree once.
"""
from __future__ import annotations

from collections import deque


def brute_force(graph: list[list[int]]) -> list[int]:
    """For each node: is the sub-graph reachable from it acyclic?"""
    n = len(graph)
    safe = []
    for s in range(n):
        reach = {s}
        stack = [s]
        while stack:
            u = stack.pop()
            for v in graph[u]:
                if v not in reach:
                    reach.add(v)
                    stack.append(v)
        indeg = {u: 0 for u in reach}
        for u in reach:
            for v in graph[u]:
                indeg[v] += 1
        queue = deque(u for u in reach if indeg[u] == 0)
        removed = 0
        while queue:
            u = queue.popleft()
            removed += 1
            for v in graph[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    queue.append(v)
        if removed == len(reach):
            safe.append(s)
    return safe


def three_colour(graph: list[list[int]]) -> list[int]:
    """Iterative white(0)/grey(1)/black-safe(2)/unsafe(3) DFS."""
    n = len(graph)
    state = [0] * n
    for s in range(n):
        if state[s]:
            continue
        state[s] = 1
        stack = [(s, 0)]
        while stack:
            u, i = stack[-1]
            if i < len(graph[u]):
                stack[-1] = (u, i + 1)
                v = graph[u][i]
                if state[v] == 0:
                    state[v] = 1
                    stack.append((v, 0))
                elif state[v] in (1, 3):  # back edge or known-unsafe successor
                    state[u] = 3
            else:
                stack.pop()
                if state[u] == 1:
                    state[u] = 2
                if stack and state[u] == 3:
                    state[stack[-1][0]] = 3
    return [u for u in range(n) if state[u] == 2]


def solve(graph: list[list[int]]) -> list[int]:
    """Reverse-graph Kahn: peel nodes whose successors are all safe."""
    n = len(graph)
    reverse: list[list[int]] = [[] for _ in range(n)]
    outdeg = [len(targets) for targets in graph]
    for u, targets in enumerate(graph):
        for v in targets:
            reverse[v].append(u)
    queue = deque(u for u in range(n) if outdeg[u] == 0)
    safe = [False] * n
    while queue:
        v = queue.popleft()
        safe[v] = True
        for u in reverse[v]:
            outdeg[u] -= 1
            if outdeg[u] == 0:
                queue.append(u)
    return [u for u in range(n) if safe[u]]


# Minimal interview version
def minimal(graph):
    rev = [[] for _ in graph]
    out = [len(t) for t in graph]
    for u, t in enumerate(graph):
        for v in t:
            rev[v].append(u)
    q = [u for u in range(len(graph)) if not out[u]]
    for v in q:  # q grows while we iterate
        for u in rev[v]:
            out[u] -= 1
            if not out[u]:
                q.append(u)
    return sorted(q)


def main() -> None:
    cases = [
        [[1, 2], [2, 3], [5], [0], [5], [], []],
        [[0]],
        [[], [0, 2], [3], []],
        [[1, 1], [2], []],
        [[1], [2], [1], [0]],
    ]
    for g in cases:
        print(f"graph={g} -> safe {solve(g)}")
    chain = [[i + 1] for i in range(9_999)] + [[]]
    print(f"chain of 10000 -> {len(solve(chain))} safe; with loop at end -> "
          f"{len(solve(chain[:-1] + [[9_999]]))} safe")
    print(f"brute force agrees: {all(brute_force(g) == solve(g) for g in cases)}")
    print(f"three-colour agrees: {all(three_colour(g) == solve(g) for g in cases)}")
    print(f"minimal: {minimal([[1, 2], [2, 3], [5], [0], [5], [], []])}")


if __name__ == "__main__":
    main()
