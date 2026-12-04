"""
Exercise 09 — Generate parentheses                 [Tier: ★ Core]
Chapter 18 · Pattern: backtracking with validity counters · Target time: 10 min

Problem
-------
Return every string of n pairs of balanced parentheses, in lexicographic order ('(' < ')').

Examples
--------
>>> solve(3)
['((()))', '(()())', '(())()', '()(())', '()()()']

Constraints
-----------
- 1 <= n <= 10

Hints
-----
- You never need to check a whole string: keep two counters, opened and closed.
- You may add '(' while opened < n, and ')' while closed < opened.
- The number of answers is the n-th Catalan number: 1, 2, 5, 14, 42, ...

Your task
---------
Implement `brute_force` (all 4^n strings, filter), `solve` (opened / closed counters).

Follow-ups
----------
- Remove the minimum number of parentheses to make a string valid (BFS or two-pass greedy).
- Several bracket types: then you need a stack instead of counters.
"""
from __future__ import annotations

from itertools import product


def _balanced(t: str) -> bool:
    depth = 0
    for ch in t:
        depth += 1 if ch == "(" else -1
        if depth < 0:
            return False
    return depth == 0


def brute_force(n: int) -> list[str]:
    raise NotImplementedError("TODO")


def solve(n: int) -> list[str]:
    raise NotImplementedError("TODO")


def main() -> None:
    print("solve(1) =", solve(1))
    print("solve(2) =", solve(2))
    print("solve(3) =", solve(3))
    print("brute force agrees for n=1..6:", all(solve(n) == brute_force(n) for n in range(1, 7)))
    print("Catalan counts n=1..10:", [len(solve(n)) for n in range(1, 11)])


if __name__ == "__main__":
    main()
