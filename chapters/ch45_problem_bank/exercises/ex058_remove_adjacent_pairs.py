"""
Exercise 058 — Cancel Adjacent Equal Pairs                [Tier: ★ Core]
Chapter 45 · Stacks and queues · Beginner · Pattern: Stack as an undo buffer · Target time: 10 min

Problem
-------
A string of lowercase letters is reduced by a single rule: whenever two equal letters sit
next to each other, both vanish. Removals can bring new equal letters together, so keep
applying the rule until no equal neighbours remain. Return the final string (it is the same
whatever order you remove pairs in). (Resembles "Remove All Adjacent Duplicates In String".)

Examples
--------
>>> solve("abbaca")
'ca'
>>> solve("azxxzy")
'ay'
>>> solve("aaa")
'a'

Constraints
-----------
- 0 <= len(s) <= 10^5
- s contains lowercase English letters only.

Hidden edge cases
-----------------
- Everything cancels ("abba" -> "").
- Odd runs leave one letter behind ("aaa" -> "a").
- Cascades many levels deep ("abccba" -> "").
- Empty input.

Hints
-----
1. When a letter arrives, the only letter it can cancel with is the last surviving one.
2. Which data structure gives you "the last surviving letter" and lets you take it back?

Follow-ups
----------
- Remove runs of exactly k equal adjacent letters (store [letter, count] on the stack).
- Return how many removals happened.
- Brackets: the same stack idea checks "()" nesting (see Chapter 12 ex01).

Common wrong answers
--------------------
- A single pass that removes pairs without letting removals cascade ("abba" -> "aa").
- Using `str.replace` in a loop for all 26 doubled letters: correct but quadratic.
- Building the answer by string concatenation inside the loop (O(n^2) copies).
"""
from __future__ import annotations


def brute_force(s: str) -> str:
    """Cut out the first equal pair, rescan from the start."""
    raise NotImplementedError("TODO")


def solve(s: str) -> str:
    """Stack: each new letter either cancels the top or is pushed."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(s):
    raise NotImplementedError("TODO")


def main() -> None:
    for s in ("abbaca", "azxxzy", "aaa", "abba", "abccba", "", "abc"):
        print(f"{s!r:>9} -> {solve(s)!r}")
    print(f"long cascade: {solve('ab' * 25_000 + 'ba' * 25_000)!r}")
    print(f"minimal: {minimal('mississippi')!r}")


if __name__ == "__main__":
    main()
