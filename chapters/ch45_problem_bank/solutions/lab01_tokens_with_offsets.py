"""
AI Lab 01 — Tokens with Character Offsets                  [Tier: ★ Core]
Chapter 45 · AI lab · Beginner · Theme: tokenisation · Target time: 15 min

Problem
-------
A highlighting UI and a PII redactor both need to know *where* each token came from, not
just what it is. Write `solve(text)` returning a list of `(token, start, end)` triples with
`text[start:end] == token`, in order. The tokenisation rule:

- A **word** is a maximal run of word characters (letters, digits, underscore — what `\\w`
  matches), where a single apostrophe *between* two word characters joins them
  ("don't", "rock'n'roll" stay whole).
- Every other non-whitespace character is a token on its own ("!", ",", "'", "€").
- Whitespace (spaces, tabs, newlines) separates tokens and is never part of one.

See also: Chapter 38 ex01 (character and word tokenizers without offsets).

Examples
--------
>>> solve("Hi, Bob!")
[('Hi', 0, 2), (',', 2, 3), ('Bob', 4, 7), ('!', 7, 8)]
>>> solve("don't  stop")
[("don't", 0, 5), ('stop', 7, 11)]
>>> solve("")
[]

Constraints
-----------
- 0 <= len(text) <= 10^5; any Unicode text.
- O(n) time is expected.

Hidden edge cases
-----------------
- Only whitespace -> [].
- Apostrophe at a word edge ("dogs'", "'quoted'") is its own token; two apostrophes in a
  row ("a''b") do not join.
- Non-ASCII letters ("café", "naïve") are word characters; offsets are code-point offsets.
- Tabs and newlines are separators, so offsets after them must still be exact.

Hints
-----
1. Walk the string with an index; skip whitespace; decide "word" or "single symbol" from
   the current character.
2. Inside a word, an apostrophe continues it only if the *next* character is a word char.

Approach ladder
---------------
1. Brute force — at every unclaimed non-space position try every end, longest first, and
   keep the longest slice that is a valid token. O(n^2) checks (each O(n)) -> O(n^3) worst
   case, O(1) extra. Easy to trust, too slow for long documents.
2. Split-then-find — `text.split()`, cut each piece into words/symbols, and recover offsets
   with `text.find(piece, cursor)`. O(n) but two passes and fiddly cursor bookkeeping.
3. Optimal — one left-to-right scan that emits tokens with their offsets directly.
   O(n) time, O(n) output. We move up because offsets fall out of the scan for free.

Complexity
----------
Optimal: O(n) time, O(number of tokens) space for the output.

Follow-ups
----------
- Return byte offsets for a UTF-8 buffer instead of code-point offsets.
- Map each token back after normalisation (lowercasing "İ" changes length).
- Merge offsets of subword pieces back into whole-word spans.

Common wrong answers
--------------------
- Recovering offsets with `text.index(token)` from the start: repeated tokens all get
  the first position.
- Treating `str.isalpha` as "word char", which splits "COVID19" and "snake_case".
- Joining any apostrophe, so "dogs' toys" yields "dogs'".
"""
from __future__ import annotations

import re


def _is_word(c: str) -> bool:
    return c.isalnum() or c == "_"  # exactly what the regex \w matches


def _valid_token(s: str) -> bool:
    if len(s) == 1:
        return not s.isspace()
    if not (_is_word(s[0]) and _is_word(s[-1])):
        return False
    for i, c in enumerate(s):
        if c == "'":
            if not (_is_word(s[i - 1]) and _is_word(s[i + 1])):
                return False
        elif not _is_word(c):
            return False
    return True


def brute_force(text: str) -> list[tuple[str, int, int]]:
    """Longest valid token at each unclaimed position (O(n^3) worst case)."""
    out, i, n = [], 0, len(text)
    while i < n:
        if text[i].isspace():
            i += 1
            continue
        for j in range(n, i, -1):
            if _valid_token(text[i:j]):
                out.append((text[i:j], i, j))
                i = j
                break
    return out


def solve(text: str) -> list[tuple[str, int, int]]:
    """Single left-to-right scan emitting (token, start, end)."""
    out: list[tuple[str, int, int]] = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c.isspace():
            i += 1
            continue
        start = i
        if _is_word(c):
            i += 1
            while i < n:
                if _is_word(text[i]):
                    i += 1
                elif text[i] == "'" and i + 1 < n and _is_word(text[i + 1]):
                    i += 2  # apostrophe joins only when a word char follows
                else:
                    break
        else:
            i += 1
        out.append((text[start:i], start, i))
    return out


# Minimal interview version
def minimal(text):
    return [(m.group(), m.start(), m.end()) for m in re.finditer(r"\w+(?:'\w+)*|[^\w\s]", text)]


def main() -> None:
    for text in ("Hi, Bob!", "don't  stop", "", "   \t\n", "rock'n'roll dogs' 'quoted'",
                 "a''b", "café naïve COVID19 snake_case", "line1\nline2\tend."):
        print(f"{text!r:36} -> {solve(text)}")
    sample = "It's 9:30, isn't it? Yes -- it's!"
    toks = solve(sample)
    print(f"offsets exact: {all(sample[s:e] == t for t, s, e in toks)}")
    print(f"brute force agrees: {brute_force(sample) == toks}")
    print(f"minimal agrees: {minimal(sample) == toks}")


if __name__ == "__main__":
    main()
