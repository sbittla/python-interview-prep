"""
AI Lab 06 — Unigram Tokenizer: Best Segmentation by Viterbi  [Tier: ◆ Extended]
Chapter 45 · AI lab · Advanced · Theme: tokenisation · Target time: 30 min

Problem
-------
A Unigram LM tokenizer (the SentencePiece default) stores a log-probability for every piece
and encodes a string as the segmentation with the **highest total log-probability**.
Write `solve(text, pieces, unk_score=-20.0)` -> (segments, score):

- `pieces` maps piece -> log-probability (a negative float).
- Any single character that is not a piece may still be used on its own at cost
  `unk_score` (this is how unknown characters survive).
- `segments` concatenate back to `text`; `score` is the sum of their scores.

When several segmentations share the best score, any of them is acceptable; tests compare
scores and check that the segments are valid.

Examples
--------
>>> P = {"un": -2.0, "related": -3.0, "u": -4.0, "n": -4.0, "rel": -3.0, "ated": -3.0}
>>> solve("unrelated", P)
(['un', 'related'], -5.0)
>>> solve("unz", P, unk_score=-10.0)
(['un', 'z'], -12.0)
>>> solve("", P)
([], 0.0)

Constraints
-----------
- len(text) <= 10^4; up to 10^5 pieces of length <= L (L about 16 in real vocabularies).
- O(n * L) dictionary lookups are expected.

Hidden edge cases
-----------------
- Text made only of unknown characters -> one unk segment per character.
- A long piece can lose to two short ones when their scores add up higher.
- The greedy "longest piece first" answer is not always the best one.
- Pieces longer than the text must not crash the inner loop.

Hints
-----
1. best[i] = best score of any segmentation of text[:i]; best[0] = 0.
2. best[i] = max over pieces text[j:i] (i - j <= L) of best[j] + score(text[j:i]); keep a
   back-pointer to rebuild the segments.

Approach ladder
---------------
1. Brute force — enumerate all 2^(n-1) ways to cut the string, score each valid one.
   O(2^n * n) time. Only for n around 15.
2. Greedy longest-match — fast, O(n * L), but not optimal (see main()).
3. Optimal — Viterbi dynamic programming over end positions with a max piece length L.
   O(n * L) time, O(n) space. We move up because the DP is exact and as fast as greedy.

Complexity
----------
Optimal: O(n * L) time (L = longest piece), O(n) space.

Follow-ups
----------
- Return the k best segmentations (k-best Viterbi) for subword regularisation.
- Sample a segmentation in proportion to its probability (forward-filtering, backward-sampling).
- Re-estimate piece scores with EM, which is how Unigram vocabularies are trained.

Common wrong answers
--------------------
- Greedy longest match ("related" vs "rel" + "ated" can go either way depending on scores).
- Forgetting the unknown-character fallback, so best[i] stays -inf and back-tracking fails.
- Looping j over all previous positions without the L cap: O(n^2) on long inputs.
"""
from __future__ import annotations

from itertools import combinations


def _piece_score(piece: str, pieces: dict[str, float], unk_score: float) -> float | None:
    if piece in pieces:
        return pieces[piece]
    return unk_score if len(piece) == 1 else None


def brute_force(text: str, pieces: dict[str, float], unk_score: float = -20.0):
    """Try every set of cut positions (O(2^n * n))."""
    n = len(text)
    best = (float("-inf"), [])
    for k in range(n):
        for cuts in combinations(range(1, n), k):
            bounds = (0, *cuts, n)
            segs = [text[a:b] for a, b in zip(bounds, bounds[1:])]
            scores = [_piece_score(s, pieces, unk_score) for s in segs]
            if None not in scores and sum(scores) > best[0]:
                best = (sum(scores), segs)
    return (best[1], best[0]) if n else ([], 0.0)


def greedy(text: str, pieces: dict[str, float], unk_score: float = -20.0):
    """Longest piece first (fast, not optimal)."""
    longest = max(map(len, pieces), default=1)
    segs, score, i = [], 0.0, 0
    while i < len(text):
        for j in range(min(len(text), i + longest), i, -1):
            s = _piece_score(text[i:j], pieces, unk_score)
            if s is not None:
                segs.append(text[i:j])
                score += s
                i = j
                break
    return segs, score


def solve(text: str, pieces: dict[str, float], unk_score: float = -20.0):
    """Viterbi DP over end positions, piece length capped at the longest piece."""
    n = len(text)
    longest = max(map(len, pieces), default=1)
    best = [float("-inf")] * (n + 1)
    back = [0] * (n + 1)
    best[0] = 0.0
    for i in range(1, n + 1):
        for j in range(max(0, i - longest), i):
            s = _piece_score(text[j:i], pieces, unk_score)
            if s is not None and best[j] + s > best[i]:
                best[i], back[i] = best[j] + s, j
    segs, i = [], n
    while i > 0:
        segs.append(text[back[i]:i])
        i = back[i]
    return segs[::-1], best[n]


# Minimal interview version
def minimal(text, pieces, unk_score=-20.0):
    L = max(map(len, pieces), default=1)
    best = [(0.0, 0)] + [(float("-inf"), 0)] * len(text)
    for i in range(1, len(text) + 1):
        for j in range(max(0, i - L), i):
            p = text[j:i]
            s = pieces.get(p, unk_score if len(p) == 1 else None)
            if s is not None and best[j][0] + s > best[i][0]:
                best[i] = (best[j][0] + s, j)
    out, i = [], len(text)
    while i:
        out.append(text[best[i][1]:i])
        i = best[i][1]
    return out[::-1], best[-1][0]


def main() -> None:
    P = {"un": -2.0, "related": -3.0, "u": -4.0, "n": -4.0, "rel": -3.0, "ated": -3.0}
    for text in ("unrelated", "unz", "", "zzz", "relrel"):
        print(f"{text!r:12} -> {solve(text, P, unk_score=-10.0)}")
    Q = {"abc": -9.0, "ab": -2.0, "cd": -2.0, "a": -3.0, "b": -3.0, "c": -3.0, "d": -3.0}
    print(f"greedy  'abcd' -> {greedy('abcd', Q)}")
    print(f"viterbi 'abcd' -> {solve('abcd', Q)}")
    long_text = "unrelated" * 1000
    segs, score = solve(long_text, P)
    print(f"9000 chars -> {len(segs)} segments, score {score}")
    print(f"brute force agrees on score: {brute_force('unrelatedz', P)[1] == solve('unrelatedz', P)[1]}")
    print(f"minimal agrees: {minimal('unrelatedz', P) == solve('unrelatedz', P)}")


if __name__ == "__main__":
    main()
