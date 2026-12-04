"""
Exercise 106 — Fewest Bracket Deletions to Balance a String   [Tier: ◆ Extended]
Chapter 45 · Recursion and backtracking · Advanced · Pattern: Count-then-prune DFS with duplicate skipping · Target time: 40 min

Problem
-------
A string contains letters and the brackets '(' and ')'. Delete the smallest possible
number of brackets so that the remaining string is balanced (every ')' closes an earlier
'(' and none are left open). Return every distinct string you can get with that minimum
number of deletions, sorted. Letters are never deleted. (Resembles the well-known "Remove
Invalid Parentheses" problem.) See also: Chapter 18 ex09 (generating balanced strings).

Examples
--------
>>> solve("()())()")
['(())()', '()()()']
>>> solve("(a)())()")
['(a())()', '(a)()()']
>>> solve(")(")
['']

Constraints
-----------
- 0 <= len(s) <= 25; at most 20 brackets.

Hidden edge cases
-----------------
- Already balanced (or no brackets): return [s] unchanged.
- ")(" needs both removed: the answer is [''] — a list containing the empty string.
- Runs like "(((" produce the same string from different deletion choices: deduplicate
  without generating duplicates exponentially.

Hints
-----
1. One left-to-right scan tells you exactly how many '(' and ')' must go (the unmatched ones).
2. Only delete a bracket when it is the first of a run of identical brackets you are
   skipping, so equal strings are produced once.
3. Prune any prefix where closes exceed opens.

Follow-ups
----------
- Return just one valid result in O(n) (two passes: drop unmatched ')' then unmatched '(').
- Handle three bracket types where only the minimum count matters.
- Return the minimum number of deletions only (the single scan).

Common wrong answers
--------------------
- Returning [] instead of [''] when everything must go.
- Removing letters, or treating them as brackets.
- Producing duplicates and sorting them into the answer.
"""
from __future__ import annotations

from itertools import combinations


def _balanced(s: str) -> bool:
    depth = 0
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def brute_force(s: str) -> list[str]:
    """Try deletion sets of increasing size."""
    raise NotImplementedError("TODO")


def bfs(s: str) -> list[str]:
    """Delete one bracket per level until something is balanced."""
    raise NotImplementedError("TODO")


def solve(s: str) -> list[str]:
    """Count the necessary deletions, then DFS deleting exactly those."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(s):
    raise NotImplementedError("TODO")


def main() -> None:
    for s in ("()())()", "(a)())()", ")(", "", "abc", "(((", "((x)", ")a)b(c(", "(()(()"):
        print(f"{s!r:12} -> {solve(s)}")
    s = "(" * 10 + ")" * 5 + "(" * 5
    print(f"10 open, 5 close, 5 open -> {solve(s)}")
    print(f"brute force agrees: {brute_force('())(()((a)') == solve('())(()((a)')}")
    print(f"bfs and minimal agree: {bfs('(()))(()') == minimal('(()))(()') == solve('(()))(()')}")


if __name__ == "__main__":
    main()
