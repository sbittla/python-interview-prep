"""
Exercise 12 — Word Ladder (BFS, Bidirectional BFS) and Clone Graph   [Tier: ◆ Extended]
Chapter 16 · Pattern: implicit-graph BFS; meet in the middle; old->new map · Target time: 30 min

Problem
-------
(a) ``solve(begin, end, words)``: transform ``begin`` into ``end`` one letter at a time;
every intermediate word and ``end`` must be in ``words`` (``begin`` need not be). Return
the number of words in the shortest such sequence, counting both ends, or 0 if none.
``ladder_path`` returns one shortest sequence. ``ladder_bidirectional`` returns the same
number by searching from both ends.

(b) ``clone_graph(node)``: deep-copy a connected undirected graph given by one ``Node``
(``val``, ``neighbors``). The copy must share no Node objects with the original.

Examples
--------
>>> solve("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"])
5
>>> solve("hit", "cog", ["hot", "dot", "dog", "lot", "log"])
0

Constraints
-----------
- Lowercase words of equal length L <= 10; up to 5000 words. If begin == end (and end is
  in words) the answer is 1.
- Clone graph: up to 100 nodes, values unique, graph may contain cycles.

Hints
-----
- Mark a word seen when it is enqueued, as in any BFS.
- Bidirectional: count words on the path; when a variant of a front word lies in the
  other frontier, the path has (front depth + back depth + 2) words.
- Clone: create the copy BEFORE exploring its neighbours, or a cycle recurses forever.

Edge cases
----------
- end not in words -> 0; begin one letter from end -> 2; begin also in words.
- Clone graph: None input; a single node with no neighbours.

Wrong-but-tempting
------------------
- DFS for the shortest ladder: finds A ladder, not the shortest.
- Removing words from the dictionary when DEQUEUED instead of enqueued: duplicates pile up.
- Clone graph with a set of visited originals but no map: you cannot find the copy to link.

Follow-ups
----------
- All shortest ladders (Word Ladder II): BFS layers with parent lists, then backtrack.
- Minimum genetic mutation: same problem with the alphabet ACGT.
- Copy a linked list with random pointers: the same old -> new dictionary.
"""
from __future__ import annotations

from collections import defaultdict, deque


def _adjacent(a: str, b: str) -> bool:
    return len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1


def ladder_brute(begin: str, end: str, words: list[str]) -> int:
    """Pairwise comparison builds the graph: O(N^2 L); then BFS."""
    raise NotImplementedError("TODO")


def _buckets(words: list[str]) -> dict[str, list[str]]:
    raise NotImplementedError("TODO")


def ladder_path(begin: str, end: str, words: list[str]) -> list[str]:
    """BFS with wildcard buckets and parent pointers. O(N L^2)."""
    raise NotImplementedError("TODO")


def solve(begin: str, end: str, words: list[str]) -> int:
    raise NotImplementedError("TODO")


def ladder_bidirectional(begin: str, end: str, words: list[str]) -> int:
    """Expand the smaller frontier one full layer at a time. Variants by substitution."""
    raise NotImplementedError("TODO")


def count_expanded(begin: str, end: str, words: list[str], bidirectional: bool) -> int:
    """Words expanded until the layer that reaches `end` (whole layers: deterministic)."""
    word_set = set(words)
    sides = [{begin}, {end}] if bidirectional else [{begin}, set()]
    seen, expanded = {begin, end} if bidirectional else {begin}, 0
    while sides[0]:
        if bidirectional and len(sides[0]) > len(sides[1]):
            sides.reverse()
        front, other = sides
        expanded += len(front)
        nxt = {w[:i] + ch + w[i + 1:] for w in front for i in range(len(w))
               for ch in "abcdefghijklmnopqrstuvwxyz"} & word_set
        if nxt & (other if bidirectional else {end}):
            return expanded
        sides[0] = nxt - seen
        seen |= nxt
    return expanded


class Node:
    def __init__(self, val: int, neighbors: list["Node"] | None = None) -> None:
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []


def build_graph(adj: list[list[int]]) -> Node | None:
    """adj[i] lists the neighbours of node i + 1 (values are 1-indexed)."""
    if not adj:
        return None
    nodes = [Node(i + 1) for i in range(len(adj))]
    for i, nbrs in enumerate(adj):
        nodes[i].neighbors = [nodes[j - 1] for j in nbrs]
    return nodes[0]


def to_adj(node: Node | None) -> list[list[int]]:
    """Inverse of build_graph (values must be 1..n)."""
    if node is None:
        return []
    seen = {node.val: node}
    stack = [node]
    while stack:
        for nb in stack.pop().neighbors:
            if nb.val not in seen:
                seen[nb.val] = nb
                stack.append(nb)
    return [[nb.val for nb in seen[v].neighbors] for v in range(1, len(seen) + 1)]


def clone_graph(node: Node | None) -> Node | None:
    """BFS with an original -> copy dict. O(V + E)."""
    raise NotImplementedError("TODO")


def main() -> None:
    words = ["hot", "dot", "dog", "lot", "log", "cog"]
    print("ladder hit->cog:", ladder_path("hit", "cog", words))
    print("length bfs / bidirectional / brute:", solve("hit", "cog", words),
          ladder_bidirectional("hit", "cog", words), ladder_brute("hit", "cog", words))
    print("no cog in list:", solve("hit", "cog", words[:-1]), ladder_bidirectional("hit", "cog", words[:-1]))
    print("one step      :", solve("hot", "dot", words), ladder_bidirectional("hot", "dot", words))

    # Implicit graph: every 6-letter word over {a, b, c, d}: 4**6 = 4096 words.
    letters = "abcd"
    big = [""]
    for _ in range(6):
        big = [w + ch for w in big for ch in letters]
    print("4096-word ladder aaaaaa->dddddd:", solve("aaaaaa", "dddddd", big),
          ladder_bidirectional("aaaaaa", "dddddd", big))
    print("words expanded  one-way:", count_expanded("aaaaaa", "dddddd", big, False),
          "| bidirectional:", count_expanded("aaaaaa", "dddddd", big, True))

    square = [[2, 4], [1, 3], [2, 4], [1, 3]]     # 1-2-3-4-1
    original = build_graph(square)
    copy = clone_graph(original)
    print("clone adjacency:", to_adj(copy), "same as original:", to_adj(copy) == square)
    print("shares a node object:", copy is original or copy.neighbors[0] is original.neighbors[0])
    print("clone(None):", clone_graph(None), "| single node:", to_adj(clone_graph(Node(1))))


if __name__ == "__main__":
    main()
