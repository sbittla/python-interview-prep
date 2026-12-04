"""
Exercise 027 — Is It a Subsequence?                          [Tier: ★ Core]
Chapter 45 · Two pointers · Beginner · Pattern: Same-direction pointers (greedy match) · Target time: 10 min

Problem
-------
Given strings `s` and `t`, decide whether `s` is a subsequence of `t`: can you delete
zero or more characters of `t`, without reordering the rest, to obtain `s`?
Then handle the follow-up: many different `s` queries against one long `t`.
(Resembles the well-known "Is Subsequence" problem.)

Examples
--------
>>> solve("ace", "abcde")
True
>>> solve("aec", "abcde")
False
>>> solve("", "abc")
True

Constraints
-----------
- 0 <= len(s) <= 100, 0 <= len(t) <= 10^4 (follow-up: up to 10^5 queries)
- Characters are arbitrary.

Hidden edge cases
-----------------
- Empty `s` is a subsequence of everything, including the empty string.
- Repeated characters: "aa" is not a subsequence of "a".
- `s` longer than `t` can never match.

Hints
-----
1. Matching the earliest possible occurrence of each character of `s` never hurts.
2. For many queries, store, for each character, the sorted list of positions where it
   appears in `t`; then "next occurrence after position p" is a binary search.

Approach ladder
---------------
1. Brute force — try every way to choose len(s) positions of `t`. Exponential
   (C(|t|, |s|) choices); only usable for tiny inputs.
2. Optimal (one query) — greedy two pointers: advance in `t` always, advance in `s`
   on a match. O(|t|) time, O(1) space. Greedy is safe because matching earlier
   leaves a superset of options for the remaining characters.
3. Many queries — index `t` once (character -> positions), then each query is
   O(|s| log |t|) with `bisect`. We move up when |t| is large and queries are many.

Complexity
----------
One query: O(|t|) time, O(1) space. Indexed: O(|t|) build, O(|s| log |t|) per query.

Follow-ups
----------
- Count how many words in a list are subsequences of `t` (index once, then query each).
- Find the shortest prefix of `t` that contains `s` as a subsequence.

Common wrong answers
--------------------
- Using `c in t` per character: ignores order ("ca" would match "abc").
- Advancing the `s` pointer without also advancing `t`, re-using one character twice.
- Using bisect_left with the current position instead of position + 1 (re-uses a match).
"""
from __future__ import annotations

from bisect import bisect_right
from collections import defaultdict
from itertools import combinations


def brute_force(s: str, t: str) -> bool:
    """Try every choice of positions; exponential, tiny inputs only."""
    return any("".join(t[i] for i in idx) == s for idx in combinations(range(len(t)), len(s)))


def solve(s: str, t: str) -> bool:
    """Greedy two pointers over t."""
    i = 0
    for ch in t:
        if i < len(s) and s[i] == ch:
            i += 1
    return i == len(s)


class SubsequenceIndex:
    """Index `t` once; answer each query in O(|s| log |t|)."""

    def __init__(self, t: str) -> None:
        self.positions: dict[str, list[int]] = defaultdict(list)
        for i, ch in enumerate(t):
            self.positions[ch].append(i)

    def contains(self, s: str) -> bool:
        pos = -1
        for ch in s:
            spots = self.positions.get(ch)
            if not spots:
                return False
            k = bisect_right(spots, pos)   # first occurrence strictly after pos
            if k == len(spots):
                return False
            pos = spots[k]
        return True


# Minimal interview version
def minimal(s, t):
    it = iter(t)
    return all(c in it for c in s)   # `in` consumes the iterator up to the match


def main() -> None:
    for s, t in (("ace", "abcde"), ("aec", "abcde"), ("", "abc"), ("", ""), ("aa", "a"), ("abc", "")):
        print(f"is {s!r} a subsequence of {t!r}? {solve(s, t)}")
    index = SubsequenceIndex("abracadabra")
    for q in ("aaa", "brr", "cdb", "abracadabra", "abracadabraa"):
        print(f"indexed query {q!r}: {index.contains(q)}")
    print(f"brute force agrees: {brute_force('ab', 'xaxb') == solve('ab', 'xaxb')}")
    print(f"minimal version: {minimal('ace', 'abcde')} {minimal('aec', 'abcde')}")


if __name__ == "__main__":
    main()
