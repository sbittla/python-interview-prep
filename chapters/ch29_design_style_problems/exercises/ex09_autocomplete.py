"""
Exercise 09 — Autocomplete System (trie-based)     [Tier: ★ Core]
Chapter 29 · Pattern: trie + per-node top-k cache · Target time: 40 min

Problem
-------
A search box suggests completions while the user types.

    ac = Autocomplete(sentences, counts, k=3)
    ac.suggest(prefix)   -> up to k stored sentences starting with prefix, ranked by
                            higher count first, then alphabetical (ASCII) order
    ac.record(sentence)  -> None; the user submitted a query: count += 1 (new if unseen)
    ac.type(ch)          -> streaming API: append ch to the current input and return
                            suggest(current input); ch == "#" submits the current input
                            (records it), resets the input and returns []

A sentence listed twice in the constructor has its counts summed.

Examples
--------
>>> ac = Autocomplete(["i love you", "island", "ironman", "i love coding"], [5, 3, 2, 2])
>>> ac.suggest("i ")
['i love you', 'i love coding']
>>> ac.suggest("i")
['i love you', 'island', 'i love coding']

Constraints
-----------
- Up to 10**4 stored sentences of length <= 100; up to 10**4 calls; k <= 10.

Hints
-----
- Rank key: `(-count, sentence)` — sorting by it gives the required order.
- In the streaming API, remember the current trie node so each keystroke is O(1) + k;
  once the prefix falls off the trie, return [] until '#'.

Follow-ups
----------
- Personalisation (blend global and per-user counts), recency decay, typo tolerance
  (edit distance <= 1), sharding the trie by first letter for scale.
"""
from __future__ import annotations

import heapq


class AutocompleteBrute:
    def __init__(self, sentences: list[str], counts: list[int], k: int = 3) -> None:
        raise NotImplementedError("TODO")

    def record(self, sentence: str) -> None:
        raise NotImplementedError("TODO")

    def suggest(self, prefix: str) -> list[str]:
        raise NotImplementedError("TODO")


# provided
class TrieNode:
    __slots__ = ("children", "top")

    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.top: list[str] = []        # cached best-k sentences in this subtree


class Autocomplete:
    def __init__(self, sentences: list[str], counts: list[int], k: int = 3) -> None:
        raise NotImplementedError("TODO")

    def _rank(self, s: str) -> tuple[int, str]:
        raise NotImplementedError("TODO")

    def _refresh_path(self, sentence: str) -> None:
        """Insert sentence's path and update the top-k cache of every node on it."""
        raise NotImplementedError("TODO")

    def _path(self, sentence: str):
        raise NotImplementedError("TODO")

    def record(self, sentence: str) -> None:
        raise NotImplementedError("TODO")

    def suggest(self, prefix: str) -> list[str]:
        raise NotImplementedError("TODO")

    def suggest_dfs(self, prefix: str) -> list[str]:
        """Rung 2 (no caches): walk the subtree and pick the best k with a heap."""
        raise NotImplementedError("TODO")

    def type(self, ch: str) -> list[str]:
        raise NotImplementedError("TODO")


def main() -> None:
    sentences = ["i love you", "island", "ironman", "i love coding", "iris", "ice cream"]
    counts = [5, 3, 2, 2, 2, 1]
    ac = Autocomplete(sentences, counts)
    brute = AutocompleteBrute(sentences, counts)
    for p in ["i", "i ", "ir", "is", "x", ""]:
        print(f"suggest({p!r:<5}) -> {ac.suggest(p)}   dfs agrees: {ac.suggest_dfs(p) == brute.suggest(p) == ac.suggest(p)}")

    print("\nstreaming input 'i a#' then 'i a' again:")
    for ch in "i a#i a":
        print(f"  type({ch!r}) -> {ac.type(ch)}")
    for _ in range(3):
        ac.record("iris")
    print("after 3 more 'iris' searches, suggest('i') ->", ac.suggest("i"))


if __name__ == "__main__":
    main()
