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

Approach ladder
---------------
1. Brute force — for r = 0, 1, 2, ... try every set of r bracket positions to delete and keep
   the balanced results; stop at the first r that yields any. O(2^b * n) time for b
   brackets, O(n) space per candidate.
2. BFS by levels — delete one bracket from every string in the current level (deduplicated
   with a set) until some string is balanced. Same exponential worst case but explores
   by deletion count naturally; O(level size * n) memory.
3. Optimal — scan once to get the exact counts (L opens and R closes to delete), then DFS
   that deletes only those, skips duplicate deletions in runs, and prunes negative
   balance. Exponential only in the number of necessary deletions: O(C(b, L+R) * n) time,
   O(n) depth. We move up because no wasted deletions are ever explored.

Complexity
----------
Optimal: O(C(b, L+R) * n) time where b is the bracket count, O(n) recursion depth.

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
    positions = [i for i, ch in enumerate(s) if ch in "()"]
    for r in range(len(positions) + 1):
        found = set()
        for drop in combinations(positions, r):
            dropped = set(drop)
            t = "".join(ch for i, ch in enumerate(s) if i not in dropped)
            if _balanced(t):
                found.add(t)
        if found:
            return sorted(found)
    return [""]


def bfs(s: str) -> list[str]:
    """Delete one bracket per level until something is balanced."""
    level = {s}
    while level:
        good = sorted(t for t in level if _balanced(t))
        if good:
            return good
        level = {t[:i] + t[i + 1:] for t in level for i, ch in enumerate(t) if ch in "()"}
    return [""]


def solve(s: str) -> list[str]:
    """Count the necessary deletions, then DFS deleting exactly those."""
    extra_open = extra_close = 0
    for ch in s:
        if ch == "(":
            extra_open += 1
        elif ch == ")":
            if extra_open:
                extra_open -= 1
            else:
                extra_close += 1

    out: set[str] = set()
    path: list[str] = []
    deleted = [False] * len(s)  # deleted[i] is True while s[i] is dropped on this branch

    def dfs(i: int, depth: int, rem_open: int, rem_close: int) -> None:
        if i == len(s):
            if depth == 0 and rem_open == 0 and rem_close == 0:
                out.add("".join(path))
            return
        ch = s[i]
        # Option 1: delete this bracket — only if it starts a run of identical brackets
        # (deleting a later one in the same run yields the same string).
        if (ch == "(" and rem_open) or (ch == ")" and rem_close):
            if i == 0 or s[i - 1] != ch or deleted[i - 1]:
                deleted[i] = True
                dfs(i + 1, depth, rem_open - (ch == "("), rem_close - (ch == ")"))
                deleted[i] = False
        # Option 2: keep it.
        if ch == "(":
            new_depth = depth + 1
        elif ch == ")":
            new_depth = depth - 1
            if new_depth < 0:
                return
        else:
            new_depth = depth
        path.append(ch)
        dfs(i + 1, new_depth, rem_open, rem_close)
        path.pop()

    dfs(0, 0, extra_open, extra_close)
    return sorted(out)


# Minimal interview version
def minimal(s):
    def ok(t):
        d = 0
        for c in t:
            d += (c == "(") - (c == ")")
            if d < 0:
                return False
        return d == 0

    level = {s}
    while True:
        good = [t for t in level if ok(t)]
        if good:
            return sorted(good)
        level = {t[:i] + t[i + 1:] for t in level for i in range(len(t)) if t[i] in "()"}


def main() -> None:
    for s in ("()())()", "(a)())()", ")(", "", "abc", "(((", "((x)", ")a)b(c(", "(()(()"):
        print(f"{s!r:12} -> {solve(s)}")
    s = "(" * 10 + ")" * 5 + "(" * 5
    print(f"10 open, 5 close, 5 open -> {solve(s)}")
    print(f"brute force agrees: {brute_force('())(()((a)') == solve('())(()((a)')}")
    print(f"bfs and minimal agree: {bfs('(()))(()') == minimal('(()))(()') == solve('(()))(()')}")


if __name__ == "__main__":
    main()
