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

Approach ladder
---------------
(a) Word ladder (N words of length L):
1. Brute force — build the graph by comparing every pair of words: O(N^2 L), then BFS.
2. Improved   — BFS with wildcard buckets: "h*t" -> [hot, hit]. Building buckets is
   O(N L^2) (L patterns per word, each an O(L) slice); BFS then visits each word once.
   Or generate the 25 L one-letter variants of each word and test set membership.
3. Optimal in practice — bidirectional BFS: grow a frontier from each end and always
   expand the SMALLER one; stop when they touch. Same worst case, but with branching b
   and distance d it explores about 2 b^(d/2) words instead of b^d.
(b) Clone graph: BFS/DFS with a dict original -> copy, O(V + E). The dict is both the
   visited set and the way to wire an edge to a copy that already exists.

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


def _adjacent(a: str, b: str) -> bool:  # keep
    return len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1


def ladder_brute(begin: str, end: str, words: list[str]) -> int:
    """Pairwise comparison builds the graph: O(N^2 L); then BFS."""
    nodes = list(dict.fromkeys([begin] + words))
    adj = {w: [x for x in nodes if _adjacent(w, x)] for w in nodes}
    if end not in words:
        return 0
    dist = {begin: 1}
    q = deque([begin])
    while q:
        w = q.popleft()
        if w == end:
            return dist[w]
        for x in adj[w]:
            if x not in dist:
                dist[x] = dist[w] + 1
                q.append(x)
    return 0


def _buckets(words: list[str]) -> dict[str, list[str]]:
    buckets: dict[str, list[str]] = defaultdict(list)
    for w in words:
        for i in range(len(w)):
            buckets[w[:i] + "*" + w[i + 1:]].append(w)
    return buckets


def ladder_path(begin: str, end: str, words: list[str]) -> list[str]:
    """BFS with wildcard buckets and parent pointers. O(N L^2)."""
    if end not in words:
        return []
    buckets = _buckets(words)
    parent = {begin: None}
    q = deque([begin])
    while q:
        w = q.popleft()
        if w == end:
            path = []
            while w is not None:
                path.append(w)
                w = parent[w]
            return path[::-1]
        for i in range(len(w)):
            for x in buckets.get(w[:i] + "*" + w[i + 1:], ()):
                if x not in parent:
                    parent[x] = w
                    q.append(x)
    return []


def solve(begin: str, end: str, words: list[str]) -> int:
    return len(ladder_path(begin, end, words))


def ladder_bidirectional(begin: str, end: str, words: list[str]) -> int:
    """Expand the smaller frontier one full layer at a time. Variants by substitution."""
    word_set = set(words)
    if end not in word_set:
        return 0
    if begin == end:
        return 1
    alphabet = sorted(set("".join(word_set)))
    front, back = {begin}, {end}
    seen = {begin, end}
    length = 1                               # words on a path joining front and back, minus 1
    while front and back:
        if len(front) > len(back):
            front, back = back, front        # always grow the smaller side
        nxt = set()
        for w in front:
            for i in range(len(w)):
                for ch in alphabet:
                    cand = w[:i] + ch + w[i + 1:]
                    if cand in back:
                        return length + 1
                    if cand in word_set and cand not in seen:
                        seen.add(cand)
                        nxt.add(cand)
        front = nxt
        length += 1
    return 0


def count_expanded(begin: str, end: str, words: list[str], bidirectional: bool) -> int:  # keep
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


class Node:  # keep
    def __init__(self, val: int, neighbors: list["Node"] | None = None) -> None:
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []


def build_graph(adj: list[list[int]]) -> Node | None:  # keep
    """adj[i] lists the neighbours of node i + 1 (values are 1-indexed)."""
    if not adj:
        return None
    nodes = [Node(i + 1) for i in range(len(adj))]
    for i, nbrs in enumerate(adj):
        nodes[i].neighbors = [nodes[j - 1] for j in nbrs]
    return nodes[0]


def to_adj(node: Node | None) -> list[list[int]]:  # keep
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
    if node is None:
        return None
    copies = {node: Node(node.val)}
    q = deque([node])
    while q:
        u = q.popleft()
        for v in u.neighbors:
            if v not in copies:
                copies[v] = Node(v.val)      # create before exploring: cycles are safe
                q.append(v)
            copies[u].neighbors.append(copies[v])
    return copies[node]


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
