"""
Exercise 086 — Smallest Alien Alphabet                     [Tier: ★ Core]
Chapter 45 · Graphs · Advanced · Pattern: Topological sort with a min-heap · Target time: 30 min

Problem
-------
A dictionary of an alien language lists `words` (lowercase letters) already sorted in
the alien alphabet order. Derive an ordering of every letter that appears in the
words that is consistent with that sorting. Several orderings may be consistent;
return the one that is smallest as an English string (ties between unconstrained
letters go to the earlier English letter). If no ordering works, return "".
(Resembles the well-known "Alien Dictionary" problem.)
See also: Chapter 16 ex08 (course schedule) — this twist builds the edges from word
pairs, rejects the prefix trap and asks for the lexicographically smallest order.

Examples
--------
>>> solve(["wrt", "wrf", "er", "ett", "rftt"])
'wertf'
>>> solve(["z", "x", "z"])
''
>>> solve(["abc", "ab"])
''
>>> solve(["ba", "bc"])
'abc'

Constraints
-----------
- 1 <= len(words) <= 10^4; 1 <= len(word) <= 100
- Only lowercase English letters.

Hidden edge cases
-----------------
- A longer word listed before its own prefix ("abc" before "ab") is impossible.
- Letters that appear but are never compared must still be output.
- Only the FIRST differing letter of an adjacent pair gives information.
- Duplicate constraints (the same edge twice) must not inflate in-degrees.

Hints
-----
1. Compare each adjacent pair of words; the first position where they differ gives
   one edge "this letter comes before that letter".
2. Any topological order of the letter graph is consistent. To get the smallest one,
   always pick the smallest letter whose in-degree is zero.

Approach ladder
---------------
1. Brute force — try every permutation of the distinct letters in English order and
   return the first under which the word list is sorted. O(k! * total chars). Only
   viable for about 8 letters.
2. Plain Kahn — FIFO queue topological sort. O(C + k) time where C is the total
   characters; returns A valid order but not necessarily the smallest.
3. Optimal — Kahn with a min-heap of ready letters. Choosing the smallest available
   letter at each step yields the lexicographically smallest topological order.
   O(C + E log k) time, O(k + E) space with k <= 26.

Complexity
----------
Optimal: O(C + E log k) time, O(k + E) space; C = total characters, k <= 26.

Follow-ups
----------
- Return ALL valid alphabets (backtracking over ready letters).
- Is the order unique? (The ready set never has more than one letter.)
- Verify an alien-sorted list given the alphabet (the inverse problem).

Common wrong answers
--------------------
- Adding edges from every differing position, not only the first.
- Missing the prefix trap and returning an order for ["abc", "ab"].
- Forgetting isolated letters, so the answer is too short.
- Counting a duplicate edge twice in the in-degree, so a letter never becomes ready.
"""
from __future__ import annotations

import heapq
from collections import deque
from itertools import permutations


def _is_sorted(words: list[str], rank: dict[str, int]) -> bool:  # keep
    keys = [[rank[ch] for ch in w] for w in words]
    return all(keys[i] <= keys[i + 1] for i in range(len(keys) - 1))


def brute_force(words: list[str]) -> str:
    """First permutation (in English order) under which the list is sorted."""
    letters = sorted(set("".join(words)))
    for perm in permutations(letters):
        if _is_sorted(words, {ch: i for i, ch in enumerate(perm)}):
            return "".join(perm)
    return ""


def _graph(words: list[str]) -> tuple[dict[str, set[str]], dict[str, int]] | None:
    succ: dict[str, set[str]] = {ch: set() for w in words for ch in w}
    indeg = {ch: 0 for ch in succ}
    for a, b in zip(words, words[1:]):
        for x, y in zip(a, b):
            if x != y:
                if y not in succ[x]:
                    succ[x].add(y)
                    indeg[y] += 1
                break
        else:
            if len(a) > len(b):  # a longer word before its own prefix
                return None
    return succ, indeg


def kahn_fifo(words: list[str]) -> str:
    """Any valid order (FIFO queue); not necessarily the smallest."""
    built = _graph(words)
    if built is None:
        return ""
    succ, indeg = built
    queue = deque(sorted(ch for ch in indeg if indeg[ch] == 0))
    out = []
    while queue:
        ch = queue.popleft()
        out.append(ch)
        for nxt in sorted(succ[ch]):
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    return "".join(out) if len(out) == len(indeg) else ""


def solve(words: list[str]) -> str:
    """Kahn's algorithm with a min-heap: lexicographically smallest valid alphabet."""
    built = _graph(words)
    if built is None:
        return ""
    succ, indeg = built
    heap = [ch for ch in indeg if indeg[ch] == 0]
    heapq.heapify(heap)
    out = []
    while heap:
        ch = heapq.heappop(heap)
        out.append(ch)
        for nxt in succ[ch]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                heapq.heappush(heap, nxt)
    return "".join(out) if len(out) == len(indeg) else ""


# Minimal interview version
def minimal(words):
    g = {c: set() for w in words for c in w}
    deg = dict.fromkeys(g, 0)
    for a, b in zip(words, words[1:]):
        for x, y in zip(a, b):
            if x != y:
                if y not in g[x]:
                    g[x].add(y)
                    deg[y] += 1
                break
        else:
            if len(a) > len(b):
                return ""
    h = [c for c in deg if deg[c] == 0]
    heapq.heapify(h)
    res = ""
    while h:
        c = heapq.heappop(h)
        res += c
        for d in g[c]:
            deg[d] -= 1
            if deg[d] == 0:
                heapq.heappush(h, d)
    return res if len(res) == len(deg) else ""


def main() -> None:
    cases = [
        ["wrt", "wrf", "er", "ett", "rftt"],
        ["z", "x", "z"],
        ["abc", "ab"],
        ["ba", "bc"],
        ["z", "z"],
        ["qa", "qb", "pa"],
        ["cab", "cba", "a"],
    ]
    for words in cases:
        print(f"{words} -> {solve(words)!r}")
    letters = "zyxwvutsrqponmlkjihgfedcba"
    long_list = [ch * 100 for ch in letters]
    print(f"26 words in reverse English order -> {solve(long_list)!r}")
    print(f"brute force agrees: {all(brute_force(w) == solve(w) for w in cases)}")
    print(f"fifo Kahn may differ: {kahn_fifo(['ca', 'cb', 'd'])!r} vs heap {solve(['ca', 'cb', 'd'])!r}")
    print(f"minimal: {minimal(['wrt', 'wrf', 'er', 'ett', 'rftt'])!r}")


if __name__ == "__main__":
    main()
