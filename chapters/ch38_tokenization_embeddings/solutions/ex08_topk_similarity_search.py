"""
Exercise 08 — Top-K Similarity Search with NumPy                  [Tier: ★ Core]
Chapter 38 · Pattern: normalise + matmul + partial selection · Target time: 25 min

Problem
-------
You have N document vectors ``D`` (N, d) and one or more query vectors. Return the K most
cosine-similar documents as ``(id, score)`` pairs, best first, with a *deterministic*
order: higher score first, and on equal scores the smaller id first.

- ``topk_sort(scores, k)``: reference rung, full sort.
- ``topk(scores, k)``: O(N + c log c) with ``np.partition``, where c is the number of
  candidates scoring at least the k-th best value (c = k unless there are ties).
- ``search(Q, D, k)``: normalise, one matmul for all queries, then ``topk`` per row.
  Returns ``list[list[tuple[int, float]]]`` (one list per query).
- ``topk_streaming(query, chunks, k)``: the corpus arrives in chunks too big to hold at
  once; keep a size-k heap, memory O(k + chunk).

Examples
--------
>>> topk(np.array([0.2, 0.9, 0.5, 0.9]), 2)
[(1, 0.9), (3, 0.9)]
>>> topk(np.array([0.2, 0.9]), 5)          # k > N: everything, sorted
[(1, 0.9), (0, 0.2)]

Constraints
-----------
- ``k <= 0`` -> ``[]``; ``k >= N`` -> all N, sorted.
- NaN scores -> ``ValueError`` (NaN breaks every comparison-based ranking silently).
- A zero query (or zero document) has cosine 0 with everything; it must not produce NaN.

Edge cases
----------
- Ties straddling the k-th place: ``[0.9, 0.5, 0.5, 0.5]`` with k = 2 must give ids 0, 1.
- N = 0, k = 0, k > N, a single query given as shape (d,).
- Duplicate documents (identical vectors) tie exactly; the id rule decides.

Hints
-----
- The k-th largest value is ``np.partition(scores, N - k)[N - k]``.
- ``np.lexsort((ids, -scores))`` sorts by score descending, then id ascending.
- ``heapq`` min-heap of ``(score, -id)``: its root is the current worst kept item.

Approach ladder
---------------
1. Brute force — ``topk_sort``: sort all N by (-score, id): O(N log N) per query. Correct
   and simple; wasteful when N = 10^6 and k = 10.
2. Improved   — ``topk``: partial selection. ``np.partition`` finds the k-th value in O(N),
   then only the c >= k candidates are sorted: O(N + c log c). Why move up: the sort of
   N items was the bottleneck once the matmul is done.
3. Batched    — ``search``: normalise D once at index time; all queries in one
   (q, d) @ (d, N) matmul, O(q·N·d) in BLAS instead of q Python-level passes.
4. Streaming  — ``topk_streaming``: when D does not fit in memory, score chunk by chunk and
   keep a k-heap: O(N log k) time, O(k + chunk) memory. Beyond this, exact search is
   replaced by approximate indexes (Chapter 40, §40.7).

Wrong but tempting
------------------
- ``np.argpartition(-s, k)[:k]``: the right *set* of scores, but which of several tied
  items at the boundary you get is arbitrary, and the k items come back unsorted.
- ``np.argsort(s)[::-1][:k]``: the default sort is not stable, so ties come out in no
  guaranteed order; with ``kind="stable"`` the reversal makes the *larger* id always win.
- Ranking by raw dot product with unnormalised vectors when you meant cosine.
- Asserting exact equality of scores computed by two code paths: a matrix-matrix and a
  matrix-vector product can differ in the last bit (depending on the BLAS build), which
  can even swap two "tied" items. Compare ids plus scores with a tolerance.

Follow-ups
----------
- Filtering (metadata, permissions): before or after ranking? (→ §40.4)
- How do you evaluate an approximate index? Recall@K against this exact search.
"""
from __future__ import annotations

import heapq
from pathlib import Path

import numpy as np

from ex05_hashed_embeddings import embed_many

DATA = Path(__file__).resolve().parent.parent / "data" / "corpus.txt"


def _check(scores: np.ndarray) -> np.ndarray:
    scores = np.asarray(scores, dtype=np.float64)
    if scores.ndim != 1:
        raise ValueError("scores must be 1-D")
    if np.isnan(scores).any():
        raise ValueError("NaN score")
    return scores


def topk_sort(scores: np.ndarray, k: int) -> list[tuple[int, float]]:
    """Rung 1: full sort by (-score, id). O(N log N)."""
    scores = _check(scores)
    if k <= 0:
        return []
    order = np.lexsort((np.arange(len(scores)), -scores))[:k]
    return [(int(i), float(scores[i])) for i in order]


def topk(scores: np.ndarray, k: int) -> list[tuple[int, float]]:
    """Rung 2: partition to the k-th value, then sort only the candidates."""
    scores = _check(scores)
    n = len(scores)
    if k <= 0 or n == 0:
        return []
    if k >= n:
        return topk_sort(scores, n)
    kth = np.partition(scores, n - k)[n - k]          # k-th largest value, O(N)
    cand = np.flatnonzero(scores >= kth)              # k items, more if tied at kth
    order = cand[np.lexsort((cand, -scores[cand]))][:k]
    return [(int(i), float(scores[i])) for i in order]


def l2_normalize(X: np.ndarray) -> np.ndarray:
    X = np.asarray(X, dtype=np.float64)
    norms = np.linalg.norm(X, axis=-1, keepdims=True)
    return np.divide(X, norms, out=np.zeros_like(X), where=norms > 0)


def search(Q: np.ndarray, D: np.ndarray, k: int) -> list[list[tuple[int, float]]]:
    """Rung 3: cosine top-k for every query row in one matmul."""
    Q = np.atleast_2d(Q)
    S = l2_normalize(Q) @ l2_normalize(D).T           # (q, N) cosines
    return [topk(row, k) for row in S]


def topk_streaming(query: np.ndarray, chunks, k: int) -> list[tuple[int, float]]:
    """Rung 4: chunks is an iterable of (start_id, block); memory O(k + block)."""
    if k <= 0:
        return []
    q = l2_normalize(query)
    heap: list[tuple[float, int]] = []                # min-heap of (score, -id): root = worst
    for start, block in chunks:
        scores = _check(l2_normalize(block) @ q)
        for j, s in enumerate(scores):
            item = (float(s), -(start + j))
            if len(heap) < k:
                heapq.heappush(heap, item)
            elif item > heap[0]:                      # better score, or same score smaller id
                heapq.heapreplace(heap, item)
    return [(-neg_id, s) for s, neg_id in sorted(heap, key=lambda t: (-t[0], -t[1]))]


def main() -> None:
    s = np.array([0.6, 0.9, 0.8, 0.2, 0.3, 0.9, 0.0, 0.8])
    print(f"scores {s.tolist()}, k=3")
    print(f"  topk_sort: {topk_sort(s, 3)}")
    print(f"  topk:      {topk(s, 3)}")
    print(f"  argpartition(-s, 2)[:3] -> ids {np.argpartition(-s, 2)[:3].tolist()}  (tie member arbitrary, unsorted)")
    print(f"  argsort(s)[::-1][:3]    -> ids {np.argsort(s, kind='stable')[::-1][:3].tolist()}  (kind='stable': larger id wins each tie)")
    print(f"k=0: {topk(s, 0)}  k=99: {[i for i, _ in topk(s, 99)]}  empty: {topk(np.array([]), 3)}")
    try:
        topk(np.array([0.3, np.nan]), 1)
    except ValueError as e:
        print(f"NaN -> ValueError: {e}")

    rng = np.random.default_rng(38)
    D = rng.standard_normal((2000, 32))
    D[100] = D[7]                                      # exact duplicate -> exact tie
    D[5] = 0.0                                         # zero document
    Q = rng.standard_normal((4, 32))
    Q[1] = D[7] * 3.0                                  # same direction as doc 7 and 100
    Q[3] = 0.0                                         # zero query
    res = search(Q, D, 3)
    S = l2_normalize(Q) @ l2_normalize(D).T
    print(f"\nsearch: 4 queries x 2000 docs, k=3")
    print(f"  query 1 (3 x doc 7): {[(i, round(v, 6)) for i, v in res[1]]}")
    print(f"  zero query: {[(i, v) for i, v in res[3]]}")
    print(f"  all rows agree with full sort: {all(res[r] == topk_sort(S[r], 3) for r in range(4))}")
    chunks = ((start, D[start:start + 300]) for start in range(0, len(D), 300))
    stream = topk_streaming(Q[1], chunks, 3)
    print(f"  streaming (chunks of 300): {[(i, round(v, 6)) for i, v in stream]}")
    print(f"  same ids, scores within 1e-12: {[i for i, _ in stream] == [i for i, _ in res[1]] and np.allclose([v for _, v in stream], [v for _, v in res[1]], rtol=0, atol=1e-12)}")
    ties = np.round(rng.random(500), 1)                # only 11 distinct values: many ties
    print(f"  heavy ties, k=1..50 all agree: {all(topk(ties, k) == topk_sort(ties, k) for k in range(1, 51))}")

    lines = sorted(set(DATA.read_text(encoding="utf-8").splitlines()))
    E = embed_many(lines, 256)                         # hashed embedder from ex05
    print(f"\nsemantic-ish search over {len(lines)} distinct corpus lines (hashed embedder):")
    for query in ["my laptop crashed", "a horse in the barn"]:
        hits = search(embed_many([query], 256), E, 3)[0]
        print(f"  {query!r}:")
        for i, sc in hits:
            print(f"     {sc:.3f}  {lines[i]}")


if __name__ == "__main__":
    main()
