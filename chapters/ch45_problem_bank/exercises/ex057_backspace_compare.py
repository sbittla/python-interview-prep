"""
Exercise 057 — Compare Two Strings Typed With Backspaces                [Tier: ★ Core]
Chapter 45 · Stacks and queues · Beginner · Pattern: Stack / reverse scan with a skip counter · Target time: 10 min

Problem
-------
Two people type into plain text boxes. Each keystroke is a lowercase letter, or `#`, which
erases the character just before the cursor (a `#` on an empty box does nothing). Given the
two keystroke strings, return True if both boxes end up showing exactly the same text.
(Resembles the well-known "Backspace String Compare" problem.)

Examples
--------
>>> solve("ab#c", "ad#c")
True
>>> solve("a##c", "#a#c")
True
>>> solve("a#c", "b")
False

Constraints
-----------
- 0 <= len(s), len(t) <= 10^5
- Characters are lowercase letters or '#'.
- The optimal answer uses O(1) extra space.

Hidden edge cases
-----------------
- Backspaces on an empty box ("###a" types just "a").
- Both strings erase to empty ("a#", "##").
- A backspace that cancels a letter which would otherwise mismatch ("xa#" vs "x").
- Strings of very different lengths that still type the same text.

Hints
-----
1. A stack gives the final text directly: push letters, pop on '#'.
2. For O(1) space, read from the right: a '#' tells you to skip the next letter you meet.

Follow-ups
----------
- Support a "delete word" key that erases back to the previous space.
- Stream the keystrokes: answer after every key without storing the strings.
- Return the first position where the two final texts differ.

Common wrong answers
--------------------
- Popping from an empty stack on a leading '#' (IndexError).
- In the reverse scan, comparing as soon as one side finds a letter while the other side
  is still skipping.
- Returning True when one string is exhausted and the other still has a surviving letter.
"""
from __future__ import annotations

from itertools import zip_longest


def typed(s: str) -> str:
    """Final text after applying backspaces (stack)."""
    raise NotImplementedError("TODO")


def brute_force(s: str, t: str) -> bool:
    """Build both final texts and compare."""
    raise NotImplementedError("TODO")


def _next_letter(s: str, i: int) -> int:
    """Index of the next surviving letter at or before i (-1 if none)."""
    raise NotImplementedError("TODO")


def solve(s: str, t: str) -> bool:
    """Two reverse pointers; each jumps to its next surviving letter."""
    raise NotImplementedError("TODO")


# Minimal interview version (generators keep it O(1) space)
def minimal(s, t):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [("ab#c", "ad#c"), ("a##c", "#a#c"), ("a#c", "b"), ("", "###"),
             ("xa#", "x"), ("bxj##tw", "bxo#j##tw"), ("abc", "abcd#e")]
    for s, t in cases:
        print(f"{s!r:>12} vs {t!r:<12} -> {solve(s, t)}  (typed: {typed(s)!r}, {typed(t)!r})")
    print(f"minimal agrees: {all(minimal(s, t) == solve(s, t) for s, t in cases)}")


if __name__ == "__main__":
    main()
