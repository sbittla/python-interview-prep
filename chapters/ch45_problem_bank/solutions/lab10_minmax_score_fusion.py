"""
AI Lab 10 — Hybrid Search by Normalised Score Fusion         [Tier: ◆ Extended]
Chapter 45 · AI lab · Intermediate · Theme: retrieval · Target time: 20 min

Problem
-------
A hybrid retriever gets a BM25 score list (values like 3.1 ... 17.8) and a dense cosine
list (values like 0.61 ... 0.83) for the same query. Adding raw scores lets BM25 swamp the
dense signal. Write `solve(score_lists, weights, k)`:

1. Min-max normalise each list on its own: (s - min) / (max - min). If every score in a
   list is equal (including a one-item list), every item in it gets 1.0.
2. A document missing from a list gets 0.0 from that list.
3. fused(d) = sum_i weights[i] * norm_i(d).
4. Return the top-k `(doc_id, fused)` sorted by fused descending, then doc_id ascending,
   with fused rounded to 6 decimals.

`score_lists` is a list of dicts doc_id -> score; `len(weights)` must equal
`len(score_lists)` (ValueError otherwise).

See also: Chapter 40 ex04 (reciprocal rank fusion, which uses ranks instead of scores).

Examples
--------
>>> bm25 = {"a": 17.8, "b": 9.0, "c": 3.1}
>>> dense = {"b": 0.83, "c": 0.80, "d": 0.61}
>>> solve([bm25, dense], [0.5, 0.5], 3)
[('b', 0.70068), ('a', 0.5), ('c', 0.431818)]

Constraints
-----------
- Up to 10 lists of up to 10^5 scored documents; weights are non-negative floats.
- Doc ids are strings (comparable, used for tie-breaking).

Hidden edge cases
-----------------
- A list where all scores are equal (max == min) must not divide by zero.
- An empty list contributes nothing.
- Negative scores (some rerankers output logits) normalise like any other value.
- k larger than the number of distinct documents -> all of them.

Hints
-----
1. Compute (min, max) per list once, then one pass to normalise.
2. Collect contributions in a dict keyed by doc id.

Approach ladder
---------------
1. Raw sum — add the scores as given. O(total) time, but wrong: the list with the larger
   numeric range decides everything (see main()).
2. Rank fusion (RRF) — scale-free but throws away how far apart scores are.
3. Optimal for this task — per-list min-max normalisation, weighted sum, heap top-k.
   O(total + D log k) time, O(D) space. We move up because the lists become comparable
   while keeping score gaps.

Complexity
----------
O(T + D log k) time, T = total scored entries, D = distinct documents; O(D) space.

Follow-ups
----------
- z-score normalisation, and why one extreme outlier still squashes the other scores.
- Learn the weights on a labelled query set (grid search on nDCG@10).
- Distribution-based normalisation using scores seen over many past queries.

Common wrong answers
--------------------
- Normalising over the union of documents, so missing docs drag the min down.
- Treating a constant list as 0.0 for everyone (its documents vanish from the fusion).
- Sorting ties by insertion order, which changes run to run with different inputs.
"""
from __future__ import annotations

import heapq


def _check(score_lists, weights) -> None:
    if len(score_lists) != len(weights):
        raise ValueError("one weight per score list is required")


def raw_sum(score_lists, weights, k):
    """Wrong rung: adds raw scores of different scales."""
    _check(score_lists, weights)
    fused: dict = {}
    for scores, w in zip(score_lists, weights):
        for d, s in scores.items():
            fused[d] = fused.get(d, 0.0) + w * s
    return sorted(((d, round(f, 6)) for d, f in fused.items()), key=lambda p: (-p[1], p[0]))[:k]


def brute_force(score_lists, weights, k):
    """Explicit: every document, every list, full sort."""
    _check(score_lists, weights)
    docs = sorted({d for scores in score_lists for d in scores})
    rows = []
    for d in docs:
        total = 0.0
        for scores, w in zip(score_lists, weights):
            if d in scores:
                lo, hi = min(scores.values()), max(scores.values())
                total += w * (1.0 if hi == lo else (scores[d] - lo) / (hi - lo))
        rows.append((d, total))
    rows.sort(key=lambda p: (-p[1], p[0]))
    return [(d, round(f, 6)) for d, f in rows[:k]]


def solve(score_lists, weights, k):
    """Min-max per list once, accumulate, heap top-k."""
    _check(score_lists, weights)
    fused: dict = {}
    for scores, w in zip(score_lists, weights):
        if not scores:
            continue
        lo, hi = min(scores.values()), max(scores.values())
        span = hi - lo
        for d, s in scores.items():
            fused[d] = fused.get(d, 0.0) + w * (1.0 if span == 0 else (s - lo) / span)
    top = heapq.nsmallest(k, fused.items(), key=lambda p: (-p[1], p[0]))
    return [(d, round(f, 6)) for d, f in top]


# Minimal interview version
def minimal(score_lists, weights, k):
    _check(score_lists, weights)
    out = {}
    for S, w in zip(score_lists, weights):
        if S:
            lo, hi = min(S.values()), max(S.values())
            for d, s in S.items():
                out[d] = out.get(d, 0.0) + w * ((s - lo) / (hi - lo) if hi > lo else 1.0)
    return [(d, round(f, 6)) for d, f in sorted(out.items(), key=lambda p: (-p[1], p[0]))[:k]]


def main() -> None:
    bm25 = {"a": 17.8, "b": 9.0, "c": 3.1}
    dense = {"b": 0.83, "c": 0.80, "d": 0.61}
    print(f"raw sum (BM25 dominates): {raw_sum([bm25, dense], [0.5, 0.5], 4)}")
    print(f"min-max fusion:           {solve([bm25, dense], [0.5, 0.5], 4)}")
    print(f"dense-heavy weights:      {solve([bm25, dense], [0.2, 0.8], 4)}")
    print(f"constant list:            {solve([{'x': 2.0, 'y': 2.0}, {'y': 0.1, 'z': 0.9}], [1, 1], 5)}")
    print(f"negative logits:          {solve([{'p': -3.0, 'q': -1.0}], [1.0], 2)}")
    print(f"empty list:               {solve([{}, dense], [1.0, 1.0], 2)}")
    try:
        solve([bm25], [0.5, 0.5], 2)
    except ValueError as e:
        print(f"weights mismatch -> ValueError: {e}")
    print(f"brute force agrees: {brute_force([bm25, dense], [0.3, 0.7], 4) == solve([bm25, dense], [0.3, 0.7], 4)}")
    print(f"minimal agrees: {minimal([bm25, dense], [0.3, 0.7], 4) == solve([bm25, dense], [0.3, 0.7], 4)}")


if __name__ == "__main__":
    main()
