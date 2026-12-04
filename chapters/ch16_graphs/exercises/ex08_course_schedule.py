"""
Exercise 08 — Course Schedule (Topological Sort)        [Tier: ★ Core]
Chapter 16 · Pattern: Kahn's algorithm / DFS post-order · Target time: 20 min

Problem
-------
There are ``n`` courses 0..n-1. ``prereqs`` holds pairs (course, before) meaning
``before`` must be taken before ``course``. ``solve(n, prereqs)`` returns an order in
which all courses can be taken, or [] if impossible (a cycle). Use Kahn's algorithm
with a FIFO queue seeded in increasing node order; later nodes join the queue in the order
their in-degree reaches 0 (edges scanned in input order), so the output is deterministic. ``can_finish`` returns a bool. ``topo_dfs`` returns a
valid order using DFS post-order.

Examples
--------
>>> solve(4, [(1, 0), (2, 0), (3, 1), (3, 2)])
[0, 1, 2, 3]
>>> solve(2, [(0, 1), (1, 0)])
[]

Constraints
-----------
- 1 <= n <= 2000, 0 <= len(prereqs) <= 5000.

Hints
-----
- Edge direction: before -> course. Getting this backwards reverses the order.
- Kahn: ``order`` length != n means a cycle.
- DFS: append a node AFTER all its descendants, then reverse the list.
- Want the lexicographically smallest order? Replace the deque with a min-heap.

Follow-ups
----------
- Minimum number of semesters (parallel courses) = number of Kahn layers.
- Alien dictionary: an edge from the first differing letter of each adjacent word pair,
  then topo sort (watch for a word followed by its own prefix: invalid).
- Build systems, package installation, spreadsheet recalculation.
"""
from __future__ import annotations

import sys
from collections import deque


def brute_force(n: int, prereqs: list[tuple[int, int]]) -> list[int]:
    """Repeated scans for an available course. O(V * (V + E))."""
    raise NotImplementedError("TODO")


def topo_dfs(n: int, prereqs: list[tuple[int, int]]) -> list[int]:
    """Reverse DFS post-order with cycle detection. O(V + E)."""
    raise NotImplementedError("TODO")


def kahn_trace(n: int, prereqs: list[tuple[int, int]]) -> tuple[list[int], list[str]]:
    raise NotImplementedError("TODO")


def solve(n: int, prereqs: list[tuple[int, int]]) -> list[int]:
    """Kahn's algorithm. O(V + E)."""
    raise NotImplementedError("TODO")


def can_finish(n: int, prereqs: list[tuple[int, int]]) -> bool:
    raise NotImplementedError("TODO")


def is_valid_order(n: int, prereqs: list[tuple[int, int]], order: list[int]) -> bool:
    pos = {c: i for i, c in enumerate(order)}
    return len(order) == n and all(pos[b] < pos[c] for c, b in prereqs)


def main() -> None:
    n, pre = 6, [(1, 0), (2, 0), (3, 1), (3, 2), (4, 3), (5, 3)]
    print("edges (before -> course):", sorted((b, c) for c, b in pre))
    order, log = kahn_trace(n, pre)
    print("Kahn trace:")
    for line in log:
        print("  " + line)
    print("kahn  :", order)
    print("dfs   :", topo_dfs(n, pre), "valid:", is_valid_order(n, pre, topo_dfs(n, pre)))
    print("brute :", brute_force(n, pre))
    cyc = [(0, 1), (1, 2), (2, 0)]
    print("cycle :", solve(3, cyc), topo_dfs(3, cyc), brute_force(3, cyc), "can_finish:", can_finish(3, cyc))
    print("no prereqs:", solve(3, []))


if __name__ == "__main__":
    main()
