"""
AI Lab 05 — BPE Encoding in O(n log n) with a Heap          [Tier: ◆ Extended]
Chapter 45 · AI lab · Advanced · Theme: tokenisation · Target time: 35 min

Problem
-------
A trained BPE tokenizer is a ranked list of merges: `merges[r] = (a, b)` means "the pair
a b becomes the symbol a+b", and a lower rank is applied first. Encoding a word starts
from its characters and repeatedly merges the adjacent pair with the **lowest rank**
(the **leftmost** one if that pair occurs several times) until no adjacent pair is a merge.

The textbook loop rescans the whole word after each merge, which is O(n^2) per word. Long
"words" (minified code, base64 blobs, DNA) make that a real bottleneck. Write
`solve(word, merges)` -> list of symbols in O(n log n) using a doubly linked list of
symbols plus a min-heap of candidate pairs with lazy deletion.

See also: Chapter 38 ex03 (BPE encode/decode with the rescanning loop).

Examples
--------
>>> M = [("a", "b"), ("ab", "c"), ("c", "c")]
>>> solve("abcc", M)
['abc', 'c']
>>> solve("aaaa", [("a", "a"), ("aa", "aa")])
['aaaa']
>>> solve("", M)
[]

Constraints
-----------
- len(word) <= 10^5, len(merges) <= 10^5; symbols are non-empty strings.
- Must match the rescanning reference exactly, including tie-breaking.

Hidden edge cases
-----------------
- Overlapping repeats: "aaa" with merge (a, a) -> ["aa", "a"] (leftmost first).
- A merge whose result enables a lower-ranked pair later (ranks are not monotone in time).
- A pair listed twice in `merges`: the first (lowest) rank counts.
- Characters never mentioned in `merges` stay single symbols.

Hints
-----
1. Give every character a slot with `prev`/`next` indices; merging slot i with its next
   slot j writes the joined symbol into i and unlinks j.
2. Push (rank, i, left_symbol, right_symbol) for every mergeable neighbour pair. When you
   pop an entry, skip it if slot i was removed or its symbols changed since the push.

Approach ladder
---------------
1. Brute force — rescan all adjacent pairs, merge the best, rebuild the list, repeat.
   O(n^2) time per word, O(n) space.
2. Optimal — linked list + heap with lazy invalidation; each merge pushes at most two new
   pairs. O(n log n) time, O(n) space. We move up because each merge only changes the two
   pairs touching the merged symbol, so rescanning everything is wasted work.

Complexity
----------
Optimal: O(n log n) time per word, O(n + M) space (M = number of merges, for the rank map).

Follow-ups
----------
- Cache results per word: natural text repeats words heavily.
- Byte-level BPE: run the same algorithm over UTF-8 bytes so nothing is ever unknown.
- Merge all occurrences of the best pair in one pass (GPT-2 style) and prove it gives
  the same output.

Common wrong answers
--------------------
- Using a heap keyed by rank only: ties between equal pairs pop in arbitrary order.
- Not invalidating stale heap entries, so a symbol that was already merged is merged again.
- Building the rank map with `dict(zip(merges, range(...)))`, which keeps the *last*
  duplicate rank instead of the first.
"""
from __future__ import annotations

import heapq


def _ranks(merges: list[tuple[str, str]]) -> dict[tuple[str, str], int]:
    ranks: dict[tuple[str, str], int] = {}
    for r, pair in enumerate(merges):
        ranks.setdefault(tuple(pair), r)
    return ranks


def brute_force(word: str, merges: list[tuple[str, str]]) -> list[str]:
    """Rescan every adjacent pair after each merge (O(n^2))."""
    ranks = _ranks(merges)
    syms = list(word)
    while len(syms) > 1:
        best, best_i = None, -1
        for i in range(len(syms) - 1):
            r = ranks.get((syms[i], syms[i + 1]))
            if r is not None and (best is None or r < best):
                best, best_i = r, i
        if best is None:
            break
        syms[best_i:best_i + 2] = [syms[best_i] + syms[best_i + 1]]
    return syms


def solve(word: str, merges: list[tuple[str, str]]) -> list[str]:
    """Doubly linked symbols + min-heap of (rank, position) with lazy deletion."""
    ranks = _ranks(merges)
    n = len(word)
    sym = list(word)
    nxt = list(range(1, n + 1))
    prv = list(range(-1, n - 1))
    alive = [True] * n
    heap: list[tuple[int, int, str, str]] = []

    def push(i: int) -> None:
        j = nxt[i] if i >= 0 else n
        if i >= 0 and j < n:
            r = ranks.get((sym[i], sym[j]))
            if r is not None:
                heapq.heappush(heap, (r, i, sym[i], sym[j]))

    for i in range(n - 1):
        push(i)
    while heap:
        _, i, left, right = heapq.heappop(heap)
        j = nxt[i] if alive[i] else n
        if j >= n or sym[i] != left or sym[j] != right:
            continue  # stale: slot i or its neighbour changed after this push
        sym[i] = left + right
        alive[j] = False
        nxt[i] = nxt[j]
        if nxt[j] < n:
            prv[nxt[j]] = i
        push(prv[i])
        push(i)
    return [sym[i] for i in range(n) if alive[i]]


# Minimal interview version
def minimal(word, merges):
    rank = {}
    for r, p in enumerate(merges):
        rank.setdefault(tuple(p), r)
    s = list(word)
    while True:
        pairs = [(rank[p], i) for i, p in enumerate(zip(s, s[1:])) if p in rank]
        if not pairs:
            return s
        _, i = min(pairs)
        s[i:i + 2] = [s[i] + s[i + 1]]


def main() -> None:
    M = [("a", "b"), ("ab", "c"), ("c", "c")]
    for word, merges in (("abcc", M), ("aaaa", [("a", "a"), ("aa", "aa")]), ("aaa", [("a", "a")]),
                         ("", M), ("xyz", M), ("lower", [("l", "o"), ("lo", "w"), ("e", "r"), ("low", "er")])):
        print(f"{word!r:8} -> {solve(word, merges)}")
    dup = [("b", "c"), ("a", "b"), ("b", "c")]
    print(f"duplicate merge keeps first rank: {solve('abc', dup)}")
    long_word = "ab" * 20_000 + "c"
    out = solve(long_word, [("a", "b"), ("ab", "ab"), ("abab", "abab")])
    print(f"40001-char word -> {len(out)} symbols, first={out[0]!r}, last={out[-1]!r}")
    sample = "abcabcaabbcc"
    print(f"brute force agrees: {brute_force(sample, M) == solve(sample, M)}")
    print(f"minimal agrees: {minimal(sample, M) == solve(sample, M)}")


if __name__ == "__main__":
    main()
