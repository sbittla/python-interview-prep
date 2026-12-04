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

Approach ladder
---------------
1. Brute force — build each final text with a list used as a stack, then compare.
   O(n + m) time, O(n + m) space. Correct and the right first answer.
2. Optimal — walk both strings from the end with a skip counter each, comparing the next
   letter that survives in each. O(n + m) time, O(1) space. We move up when the
   interviewer asks for constant memory (the usual follow-up).

Complexity
----------
Optimal: O(n + m) time, O(1) extra space.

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
    stack: list[str] = []
    for ch in s:
        if ch != "#":
            stack.append(ch)
        elif stack:
            stack.pop()
    return "".join(stack)


def brute_force(s: str, t: str) -> bool:
    """Build both final texts and compare."""
    return typed(s) == typed(t)


def _next_letter(s: str, i: int) -> int:
    """Index of the next surviving letter at or before i (-1 if none)."""
    skip = 0
    while i >= 0:
        if s[i] == "#":
            skip += 1
        elif skip:
            skip -= 1
        else:
            return i
        i -= 1
    return -1


def solve(s: str, t: str) -> bool:
    """Two reverse pointers; each jumps to its next surviving letter."""
    i, j = len(s) - 1, len(t) - 1
    while True:
        i, j = _next_letter(s, i), _next_letter(t, j)
        if i < 0 or j < 0:
            return i < 0 and j < 0          # both must run out together
        if s[i] != t[j]:
            return False
        i, j = i - 1, j - 1


# Minimal interview version (generators keep it O(1) space)
def minimal(s, t):
    def letters(x):
        skip = 0
        for ch in reversed(x):
            if ch == "#":
                skip += 1
            elif skip:
                skip -= 1
            else:
                yield ch
    return all(a == b for a, b in zip_longest(letters(s), letters(t)))


def main() -> None:
    cases = [("ab#c", "ad#c"), ("a##c", "#a#c"), ("a#c", "b"), ("", "###"),
             ("xa#", "x"), ("bxj##tw", "bxo#j##tw"), ("abc", "abcd#e")]
    for s, t in cases:
        print(f"{s!r:>12} vs {t!r:<12} -> {solve(s, t)}  (typed: {typed(s)!r}, {typed(t)!r})")
    print(f"minimal agrees: {all(minimal(s, t) == solve(s, t) for s, t in cases)}")


if __name__ == "__main__":
    main()
