"""
Exercise 07 — Cycle Detection (undirected and directed)  [Tier: ★ Core]
Chapter 16 · Pattern: DFS parent tracking / three-colour DFS · Target time: 20 min

Problem
-------
(a) ``has_cycle_undirected(n, edges)``: does an undirected graph (no duplicate edges,
no self-loops) contain a cycle?
(b) ``solve(n, edges)``: does a DIRECTED graph contain a cycle?
(c) ``find_cycle(n, edges)``: return one directed cycle as a node list that starts and
ends at the same node (e.g. [1, 2, 3, 1]), or [] if acyclic. Search starts from nodes
in increasing order and follows edges in input order, so the answer is deterministic.

Examples
--------
>>> has_cycle_undirected(3, [(0, 1), (1, 2), (2, 0)])
True
>>> solve(3, [(0, 1), (1, 2), (0, 2)])
False
>>> find_cycle(4, [(0, 1), (1, 2), (2, 3), (3, 1)])
[1, 2, 3, 1]

Constraints
-----------
- 0 <= n <= 10**5.

Hints
-----
- Undirected: pass the parent along, or store (node, parent) on the stack.
- Directed: state array with values 0/1/2; set 2 when all children are done.
- Iterative directed DFS: push (node, iterator) pairs so you know when a node finishes.

Follow-ups
----------
- Detect deadlock in a wait-for graph; detect circular imports.
- Find the redundant edge that creates the cycle (Ex 09 Union-Find).
- Return ALL nodes on cycles / eventual safe states (nodes that cannot reach a cycle).
"""
from __future__ import annotations

from collections import deque

WHITE, GRAY, BLACK = 0, 1, 2


def has_cycle_undirected(n: int, edges: list[tuple[int, int]]) -> bool:
    """Iterative DFS remembering each node's parent. O(V + E)."""
    raise NotImplementedError("TODO")


def has_cycle_undirected_dsu(n: int, edges: list[tuple[int, int]]) -> bool:
    raise NotImplementedError("TODO")


def brute_force(n: int, edges: list[tuple[int, int]]) -> bool:
    """Directed: for each edge u->v check whether v reaches u. O(E (V + E))."""
    raise NotImplementedError("TODO")


def wrong_visited_only(n: int, edges: list[tuple[int, int]]) -> bool:
    """WRONG for directed graphs: 'seen before' is not the same as 'on my path'."""
    raise NotImplementedError("TODO")


def find_cycle(n: int, edges: list[tuple[int, int]]) -> list[int]:
    """Three-colour iterative DFS; reconstructs the cycle from the GRAY path."""
    raise NotImplementedError("TODO")


def solve(n: int, edges: list[tuple[int, int]]) -> bool:
    """Directed cycle detection with three-colour DFS. O(V + E)."""
    raise NotImplementedError("TODO")


def main() -> None:
    print("undirected:")
    for n, edges in [(3, [(0, 1), (1, 2), (2, 0)]), (4, [(0, 1), (1, 2), (2, 3)]), (4, [(0, 1), (2, 3)])]:
        print(f"  n={n} {edges}: dfs={has_cycle_undirected(n, edges)} dsu={has_cycle_undirected_dsu(n, edges)}")
    print("directed:")
    diamond = [(0, 1), (0, 2), (1, 3), (2, 3)]
    cases = [
        ("diamond (no cycle)", 4, diamond),
        ("1->2->3->1", 4, [(0, 1), (1, 2), (2, 3), (3, 1)]),
        ("self-loop", 2, [(0, 1), (1, 1)]),
        ("two comps", 5, [(0, 1), (2, 3), (3, 4), (4, 2)]),
        ("empty", 0, []),
    ]
    for name, n, edges in cases:
        print(f"  {name:<18} solve={solve(n, edges)!s:<5} brute={brute_force(n, edges)!s:<5} cycle={find_cycle(n, edges)}")
    print("wrong 'visited only' on diamond:", wrong_visited_only(4, diamond), "(should be False)")


if __name__ == "__main__":
    main()
