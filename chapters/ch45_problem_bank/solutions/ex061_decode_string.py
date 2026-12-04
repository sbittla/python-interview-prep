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

Approach ladder
---------------
1. Brute force — repeatedly find an innermost group `k[letters]` with a regex and replace it
   by its expansion until no brackets remain. Each pass rescans the whole growing string:
   O(passes x output) time.
2. Optimal — one left-to-right pass with a stack of (text_before, count) pairs. On ']' pop
   and set `current = text_before + count * current`. O(input + output) time with list
   joins, O(depth + output) space. We move up because each character is handled once.

Complexity
----------
Optimal: O(n + L) time and space, where L is the output length.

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
    while "[" in s:
        s = _INNERMOST.sub(lambda m: int(m.group(1)) * m.group(2), s)
    return s


def solve(s: str) -> str:
    """Stack of (pieces_before, count) contexts; pieces kept as lists for O(L) joins."""
    stack: list[tuple[list[str], int]] = []
    pieces: list[str] = []
    count = 0
    for ch in s:
        if ch.isdigit():
            count = count * 10 + int(ch)            # multi-digit counts
        elif ch == "[":
            stack.append((pieces, count))
            pieces, count = [], 0
        elif ch == "]":
            before, k = stack.pop()
            body = "".join(pieces)
            before.append(body * k)
            pieces = before
        else:
            pieces.append(ch)
    return "".join(pieces)


# Minimal interview version
def minimal(s):
    st, cur, k = [], "", 0
    for c in s:
        if c.isdigit():
            k = k * 10 + int(c)
        elif c == "[":
            st.append((cur, k))
            cur, k = "", 0
        elif c == "]":
            prev, n = st.pop()
            cur = prev + n * cur
        else:
            cur += c
    return cur


def main() -> None:
    for s in ("3[a]2[bc]", "3[a2[c]]", "ab2[x]y", "10[a]", "2[2[2[a]]]", "", "2[a]bc", "xyz"):
        print(f"{s!r:>12} -> {solve(s)!r}")
    big = solve("100[ab3[c]]")
    print(f"100[ab3[c]] -> length {len(big)}, starts {big[:10]!r}")
    print(f"minimal: {minimal('2[m3[n]]')!r}")


if __name__ == "__main__":
    main()
