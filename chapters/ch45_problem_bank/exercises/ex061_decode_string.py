"""
Exercise 061 — Expand a Run-Length Encoded String With Nesting                [Tier: ★ Core]
Chapter 45 · Stacks and queues · Intermediate · Pattern: Stack of saved contexts · Target time: 20 min

Problem
-------
An encoded string uses the rule `k[body]`, meaning `body` repeated k times. Bodies may
contain letters and further encoded groups, nested to any depth. Letters outside any
group stand for themselves. Return the fully expanded string.
(Resembles the well-known "Decode String" problem.)

Examples
--------
>>> solve("3[a]2[bc]")
'aaabcbc'
>>> solve("3[a2[c]]")
'accaccacc'
>>> solve("ab2[x]y")
'abxxy'

Constraints
-----------
- 0 <= len(s) <= 1000; the input is always well formed.
- Repeat counts are positive integers and may have several digits (e.g. "12[z]").
- The expanded output has at most 10^5 characters.

Hidden edge cases
-----------------
- Multi-digit counts: reading only one digit turns "10[a]" into "0[a]" after a stray "1".
- Letters after a closing bracket ("2[a]bc").
- Deep nesting ("2[2[2[a]]]").
- Empty input.

Hints
-----
1. When you meet '[', you must pause the current text and the current count and start a
   fresh body. When you meet ']', you resume what you paused.
2. "Pause and resume, most recent first" is a stack.

Follow-ups
----------
- Write the recursive-descent version (a function that parses one body and returns where
  it stopped).
- Encode: find the shortest such encoding of a given string (a DP problem).
- Guard against "zip bombs": reject inputs whose expansion would exceed a budget before
  building it (compute the length first).

Common wrong answers
--------------------
- Reading only one digit of the count.
- Concatenating strings in a loop so that every character is copied many times.
- Forgetting the text that came before '[' when popping.
"""
from __future__ import annotations

import re

_INNERMOST = re.compile(r"(\d+)\[([a-z]*)\]")


def brute_force(s: str) -> str:
    """Expand innermost groups with a regex until none remain."""
    raise NotImplementedError("TODO")


def solve(s: str) -> str:
    """Stack of (pieces_before, count) contexts; pieces kept as lists for O(L) joins."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(s):
    raise NotImplementedError("TODO")


def main() -> None:
    for s in ("3[a]2[bc]", "3[a2[c]]", "ab2[x]y", "10[a]", "2[2[2[a]]]", "", "2[a]bc", "xyz"):
        print(f"{s!r:>12} -> {solve(s)!r}")
    big = solve("100[ab3[c]]")
    print(f"100[ab3[c]] -> length {len(big)}, starts {big[:10]!r}")
    print(f"minimal: {minimal('2[m3[n]]')!r}")


if __name__ == "__main__":
    main()
