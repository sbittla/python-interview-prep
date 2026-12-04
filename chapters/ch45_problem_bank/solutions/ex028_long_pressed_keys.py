"""
Exercise 028 — Could a Sticky Keyboard Have Typed This?      [Tier: ◆ Extended]
Chapter 45 · Two pointers · Beginner · Pattern: Two pointers over two strings (match runs) · Target time: 15 min

Problem
-------
Someone meant to type `name`, but their keyboard sometimes repeats a key: each time
they press a key, the character may appear one or more times. Given what actually came
out (`typed`), return True if it could have come from typing `name` exactly, with some
keys repeated. Nothing may be skipped and nothing else may be inserted.
(Resembles the well-known "Long Pressed Name" problem.)

Examples
--------
>>> solve("alex", "aaleex")
True
>>> solve("saeed", "ssaaedd")
False
>>> solve("alex", "alexxr")
False

Constraints
-----------
- 1 <= len(name), len(typed) <= 10^5
- Lowercase English letters.

Hidden edge cases
-----------------
- Equal strings: True (no key repeated).
- `typed` shorter than `name`: False.
- Extra characters after the name ends: only repeats of the LAST letter are allowed
  ("alexxr" fails, "alexxx" passes).
- A double letter in `name` ("leelee") needs at least two copies in `typed`.
- An extra character at the very start ("xalex"): there is no previous key to repeat.

Hints
-----
1. Walk `typed` with one pointer and `name` with another. At each step, a typed
   character either matches the next name character or repeats the previous one.
2. Prefer the match: advancing in `name` first never hurts (think of "ee" in "leelee").

Approach ladder
---------------
1. Brute force — straight from the definition: recursion over (i in name, j in typed),
   where typed[j] either matches name[i] or repeats name[i - 1]; memoise. O(n * m) states
   in the worst case.
2. Run-length encoding — compress both strings into (letter, count) runs; they must have
   the same letters in the same order and every typed count >= the name count. O(n + m)
   time, O(n + m) space.
3. Optimal — two pointers: if typed[j] == name[i], advance both; elif typed[j] repeats
   typed[j - 1], advance j only; else fail. At the end, all of `name` must be used.
   O(n + m) time, O(1) space.

Complexity
----------
Optimal: O(len(name) + len(typed)) time, O(1) extra space.

Follow-ups
----------
- Each key repeats at most r times: compare the run counts with an upper bound too.
- Return how many keys were long-pressed (number of runs with a larger count).

Common wrong answers
--------------------
- Checking only that `name` is a subsequence of `typed` (accepts "alexxr").
- Comparing sets or Counters of characters (ignores order).
- Forgetting the final check that every character of `name` was matched.
- Treating typed[j] == typed[j - 1] as a repeat when j == 0 (index -1 wraps around in
  Python).
"""
from __future__ import annotations

from functools import lru_cache
from itertools import groupby


def brute_force(name: str, typed: str) -> bool:
    """Memoised recursion straight from the definition."""

    @lru_cache(maxsize=None)
    def ok(i: int, j: int) -> bool:
        if j == len(typed):
            return i == len(name)
        if i < len(name) and typed[j] == name[i] and ok(i + 1, j + 1):
            return True
        return i > 0 and typed[j] == name[i - 1] and ok(i, j + 1)

    return ok(0, 0)


def runs(text: str) -> list[tuple[str, int]]:
    """Run-length encoding: 'aab' -> [('a', 2), ('b', 1)]."""
    out: list[tuple[str, int]] = []
    for ch in text:
        if out and out[-1][0] == ch:
            out[-1] = (ch, out[-1][1] + 1)
        else:
            out.append((ch, 1))
    return out


def run_length(name: str, typed: str) -> bool:
    a, b = runs(name), runs(typed)
    return len(a) == len(b) and all(x == y and n <= m for (x, n), (y, m) in zip(a, b))


def solve(name: str, typed: str) -> bool:
    """Two pointers: match the next name character, or accept a repeat."""
    i = 0
    for j, ch in enumerate(typed):
        if i < len(name) and ch == name[i]:
            i += 1
        elif j == 0 or ch != typed[j - 1]:
            return False
    return i == len(name)


# Minimal interview version
def minimal(name, typed):
    a = [(k, len(list(g))) for k, g in groupby(name)]
    b = [(k, len(list(g))) for k, g in groupby(typed)]
    return len(a) == len(b) and all(x == y and n <= m for (x, n), (y, m) in zip(a, b))


def main() -> None:
    for name, typed in (("alex", "aaleex"), ("saeed", "ssaaedd"), ("alex", "alexxr"), ("alex", "alexxx"),
                        ("leelee", "lleeelee"), ("leelee", "lelee"), ("alex", "xalex"), ("a", "a"),
                        ("abc", "ab")):
        print(f"name={name!r} typed={typed!r}: {solve(name, typed)}")
    print(f"runs of 'aabccc': {runs('aabccc')}")
    pairs = [("vtkgn", "vttkgnn"), ("pyplrz", "ppyypllr"), ("kikcxmvzi", "kiikcxxmmvvzz")]
    print(f"brute force agrees: {all(brute_force(n, t) == solve(n, t) for n, t in pairs)}")
    print(f"run-length agrees: {all(run_length(n, t) == solve(n, t) for n, t in pairs)}")
    print(f"minimal version: {minimal('alex', 'aaleex')} {minimal('alex', 'alexxr')}")


if __name__ == "__main__":
    main()
