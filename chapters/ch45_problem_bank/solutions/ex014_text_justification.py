"""
Exercise 014 — Fully Justify Text                           [Tier: ○ Reference]
Chapter 45 · Arrays and strings · Advanced · Pattern: Greedy line packing + space distribution · Target time: 35 min

Problem
-------
Given a list of words and a line width W, lay the words out in lines of exactly W
characters:
- Pack greedily: put as many words on a line as fit with at least one space between them.
- Every line except the last is fully justified: extra spaces are spread between words
  as evenly as possible, and when they do not divide evenly the LEFT gaps get one more.
- A line with a single word (not the last) is left-justified and padded with spaces.
- The last line is left-justified: single spaces between words, padded on the right.
Every word is non-empty and at most W characters long.
(Resembles the well-known "Text Justification" problem.)

Examples
--------
>>> solve(["This", "is", "an", "example", "of", "text", "justification."], 16)
['This    is    an', 'example  of text', 'justification.  ']
>>> solve(["What", "must", "be", "acknowledgment", "shall", "be"], 16)
['What   must   be', 'acknowledgment  ', 'shall be        ']

Constraints
-----------
- 1 <= len(words) <= 300
- 1 <= len(words[i]) <= W <= 100

Hidden edge cases
-----------------
- A word exactly W long fills a line by itself with no padding.
- A middle line with one word: no gaps to distribute into (division by zero risk).
- The last line is left-justified even if it has several words.
- A single word overall: one left-justified line.

Hints
-----
1. Split the work: (a) decide which words go on each line, (b) render one line.
2. For a full line with g gaps and `spaces` blanks to place: each gap gets
   spaces // g, and the first spaces % g gaps get one extra.

Approach ladder
---------------
1. Round-robin — pack lines greedily, then hand out the extra spaces one at a time
   from the left gap to the right, cycling. O(W) work per line on top of the packing.
2. Optimal — same packing, but compute each gap width with divmod. O(total characters)
   overall. We move up because the arithmetic is direct and easier to reason about;
   both are linear in the output size here.

Complexity
----------
O(L) time where L = number of lines * W (the size of the output), O(L) space for it.

Follow-ups
----------
- Minimise raggedness instead of greedy packing (Knuth-Plass style DP: sum of squared
  trailing spaces over lines, O(n^2)).
- Hyphenate words longer than W.
- Centre-justify each line.

Common wrong answers
--------------------
- Counting the line length without the mandatory single spaces between words.
- Giving the extra spaces to the RIGHT gaps.
- Fully justifying the last line, or forgetting to pad it to width W.
- Dividing by (number of words - 1) when the line holds one word.
"""
from __future__ import annotations


def _pack(words: list[str], width: int) -> list[list[str]]:
    lines: list[list[str]] = []
    cur: list[str] = []
    cur_len = 0  # letters only
    for w in words:
        if cur and cur_len + len(cur) + len(w) > width:
            lines.append(cur)
            cur, cur_len = [], 0
        cur.append(w)
        cur_len += len(w)
    if cur:
        lines.append(cur)
    return lines


def round_robin(words: list[str], width: int) -> list[str]:
    out = []
    lines = _pack(words, width)
    for idx, line in enumerate(lines):
        if idx == len(lines) - 1 or len(line) == 1:
            out.append(" ".join(line).ljust(width))
            continue
        gaps = [1] * (len(line) - 1)
        spare = width - sum(map(len, line)) - len(gaps)
        g = 0
        while spare:
            gaps[g] += 1
            spare -= 1
            g = (g + 1) % len(gaps)
        text = line[0]
        for gap, w in zip(gaps, line[1:]):
            text += " " * gap + w
        out.append(text)
    return out


def solve(words: list[str], width: int) -> list[str]:
    """Greedy packing; divmod spreads spaces with the remainder on the left gaps."""
    out = []
    lines = _pack(words, width)
    for idx, line in enumerate(lines):
        if idx == len(lines) - 1 or len(line) == 1:
            out.append(" ".join(line).ljust(width))
            continue
        gaps = len(line) - 1
        base, extra = divmod(width - sum(map(len, line)), gaps)
        parts = []
        for i, w in enumerate(line[:-1]):
            parts.append(w + " " * (base + (i < extra)))
        parts.append(line[-1])
        out.append("".join(parts))
    return out


# Minimal interview version
def minimal(words, width):
    res, line, n = [], [], 0
    for w in words:
        if n + len(line) + len(w) > width:
            for i in range(width - n):
                line[i % (len(line) - 1 or 1)] += " "
            res.append("".join(line))
            line, n = [], 0
        line.append(w)
        n += len(w)
    return res + [" ".join(line).ljust(width)]


def main() -> None:
    cases = [
        (["This", "is", "an", "example", "of", "text", "justification."], 16),
        (["What", "must", "be", "acknowledgment", "shall", "be"], 16),
        (["Science", "is", "what", "we", "understand", "well", "enough", "to", "explain", "to", "a",
          "computer.", "Art", "is", "everything", "else", "we", "do"], 20),
        (["exactly"], 7),
        (["a", "b", "c", "d", "e"], 3),
    ]
    for words, width in cases:
        print(f"width {width}:")
        for line in solve(words, width):
            print(f"  |{line}|")
    ok = all(round_robin(w, k) == solve(w, k) == minimal(w, k) for w, k in cases)
    print(f"round-robin and minimal agree: {ok}")


if __name__ == "__main__":
    main()
