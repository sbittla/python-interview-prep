"""
Exercise 055 — Deep-Copy a List With Random Pointers                [Tier: ◆ Extended]
Chapter 45 · Linked lists · Intermediate · Pattern: Hash map old->new / node interleaving · Target time: 20 min

Problem
-------
Each node in a singly linked list has `val`, `next`, and an extra `random` pointer
that refers to any node in the list or to None. Produce a deep copy: brand-new
nodes whose `next` and `random` pointers mirror the original structure, with no
pointer into the original list. The original must be left unchanged.
(Resembles "Copy List with Random Pointer".)

Examples
--------
Lists are described as [(val, random_index), ...]; `describe` turns a list back into
that form so copies can be compared.

>>> describe(solve(build([(7, None), (13, 0), (11, 4), (10, 2), (1, 0)])))
[(7, None), (13, 0), (11, 4), (10, 2), (1, 0)]
>>> describe(solve(build([(1, 0)])))
[(1, 0)]
>>> solve(None) is None
True

Constraints
-----------
- 0 <= number of nodes <= 1000
- Values may repeat; identity, not value, defines structure.

Hidden edge cases
-----------------
- Random pointing to the node itself.
- Random pointers that point forward (to nodes not yet copied).
- Duplicate values — mapping by value breaks.
- Restoring the original list in the interleaving approach.

Hints
-----
1. The difficulty is a `random` pointer to a node you have not copied yet. What if you
   created all copies first?
2. For O(1) extra space: put each copy right after its original (A -> A' -> B -> B').
   Then `A'.random` is `A.random.next`.

Follow-ups
----------
- Clone a general graph (see ex083) — same dict idea with BFS/DFS.
- Clone a binary tree with random pointers.
- Why does `copy.deepcopy` work here, and why is it not an acceptable interview answer?

Common wrong answers
--------------------
- Keying the map by value instead of by node.
- Leaving the original list interleaved (mutated) after the interleaving approach.
- Copying `random` pointers that still point into the original list (shallow copy).
"""
from __future__ import annotations


class Node:
    def __init__(self, val: int, next: Node | None = None, random: Node | None = None) -> None:
        self.val = val
        self.next = next
        self.random = random


def build(spec: list[tuple[int, int | None]]) -> Node | None:
    nodes = [Node(v) for v, _ in spec]
    for i, (_, r) in enumerate(spec):
        if i + 1 < len(nodes):
            nodes[i].next = nodes[i + 1]
        nodes[i].random = nodes[r] if r is not None else None
    return nodes[0] if nodes else None


def describe(head: Node | None) -> list[tuple[int, int | None]]:
    nodes = []
    while head:
        nodes.append(head)
        head = head.next
    index = {node: i for i, node in enumerate(nodes)}
    return [(n.val, index[n.random] if n.random else None) for n in nodes]


def brute_force(head: Node | None) -> Node | None:
    """Dict from original node to its copy."""
    raise NotImplementedError("TODO")


def solve(head: Node | None) -> Node | None:
    """Interleave copies (A -> A' -> B -> B'), set randoms, unzip. O(1) extra space."""
    raise NotImplementedError("TODO")


# Minimal interview version (dict, the one to write first)
def minimal(head):
    raise NotImplementedError("TODO")


def main() -> None:
    specs = [
        [(7, None), (13, 0), (11, 4), (10, 2), (1, 0)],
        [(1, 1), (2, 1)],
        [(3, None), (3, 0), (3, None)],
        [(1, 0)],
        [],
    ]
    for spec in specs:
        original = build(spec)
        clone = solve(original)
        shares = False
        a, b = original, clone
        while a:
            shares = shares or a is b
            a, b = a.next, b.next
        print(f"{spec} -> copy {describe(clone)} | original intact: "
              f"{describe(original) == spec} | shares nodes: {shares}")
    print(f"minimal: {describe(minimal(build([(1, 1), (2, 0)])))}")


if __name__ == "__main__":
    main()
