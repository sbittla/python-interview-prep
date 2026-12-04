"""
AI Lab 09 — TF-IDF Cosine Search over Sparse Vectors         [Tier: ★ Core]
Chapter 45 · AI lab · Intermediate · Theme: retrieval · Target time: 25 min

Problem
-------
Implement the classic sparse retriever that still anchors many hybrid RAG systems.

`TfIdf(docs)` fits on a list of documents (terms: `re.findall(r"[a-z0-9]+", text.lower())`):
- tf(t, d) = raw count of t in d;
- idf(t) = ln((1 + N) / (1 + df(t))) + 1   (the smoothed form scikit-learn uses);
- each document vector tf * idf is L2-normalised.

`solve(docs, query, k)` (or `TfIdf(docs).search(query, k)`) returns the top-k
`(doc_id, score)` pairs by cosine similarity between the query vector (built the same way,
unknown terms ignored) and each document. Sort by score descending, then doc_id ascending;
leave out documents with score 0. Scores are rounded to 6 decimals.

See also: Chapter 40 ex02 (BM25, the saturating cousin of TF-IDF).

Examples
--------
>>> docs = ["red apple", "green apple pie", "red red car", "blue sky"]
>>> solve(docs, "red apple", 2)
[(0, 0.932642), (2, 0.555137)]
>>> solve(docs, "unicorn", 3)
[]

Constraints
-----------
- Up to 10^5 documents, vocabulary up to 10^6 terms; k >= 1.
- Score only documents that share at least one term with the query.

Hidden edge cases
-----------------
- Query with no known terms (or empty) -> [].
- An empty document has a zero vector: it must not cause a division by zero.
- Repeated query terms increase their weight (tf in the query counts too).
- k larger than the number of matching documents -> return all matches.

Hints
-----
1. Store each normalised document vector as a dict term -> weight, and an inverted index
   term -> [(doc_id, weight)].
2. A query only touches the posting lists of its own terms; accumulate partial dot products
   in a dict.

Approach ladder
---------------
1. Brute force — dense N x V matrix with numpy, multiply by the dense query vector.
   O(N * V) time and memory per query; impossible for a real vocabulary.
2. Optimal — sparse vectors + term-at-a-time accumulation over the query's posting lists,
   then `heapq.nsmallest` for top-k. O(sum of the query terms' posting lengths + R log k).
   We move up because a query touches a tiny fraction of the matrix.

Complexity
----------
Fit: O(total tokens). Query: O(P + R log k), P = postings touched, R = documents reached.

Follow-ups
----------
- Sublinear tf (1 + ln tf) and BM25 length normalisation.
- Prune posting lists by weight (WAND / max-score) for even faster top-k.
- Combine with dense scores (lab 10).

Common wrong answers
--------------------
- Normalising before multiplying by idf (cosine of the wrong vectors).
- Using ln(N / df) without smoothing: a term present in every document gets weight 0
  and an unseen query term divides by zero.
- Breaking score ties by dictionary order instead of doc id.
"""
from __future__ import annotations

import heapq
import math
import re
from collections import Counter, defaultdict

import numpy as np


def _terms(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _unit(vec: dict[str, float]) -> dict[str, float]:
    norm = math.sqrt(sum(w * w for w in vec.values()))
    return {t: w / norm for t, w in vec.items()} if norm else {}


class TfIdf:
    def __init__(self, docs: list[str]) -> None:
        counts = [Counter(_terms(d)) for d in docs]
        df = Counter(t for c in counts for t in c)
        n = len(docs)
        self.idf = {t: math.log((1 + n) / (1 + f)) + 1 for t, f in df.items()}
        self.postings: dict[str, list[tuple[int, float]]] = defaultdict(list)
        for doc_id, c in enumerate(counts):
            for t, w in _unit({t: tf * self.idf[t] for t, tf in c.items()}).items():
                self.postings[t].append((doc_id, w))

    def query_vector(self, query: str) -> dict[str, float]:
        c = Counter(t for t in _terms(query) if t in self.idf)
        return _unit({t: tf * self.idf[t] for t, tf in c.items()})

    def search(self, query: str, k: int) -> list[tuple[int, float]]:
        scores: dict[int, float] = defaultdict(float)
        for t, qw in self.query_vector(query).items():
            for doc_id, dw in self.postings[t]:
                scores[doc_id] += qw * dw
        best = heapq.nsmallest(k, ((-s, d) for d, s in scores.items() if s > 0))
        return [(d, round(-s, 6)) for s, d in best]


def brute_force(docs: list[str], query: str, k: int) -> list[tuple[int, float]]:
    """Dense document-term matrix with numpy (O(N * V) per query)."""
    vocab = sorted({t for d in docs for t in _terms(d)})
    col = {t: j for j, t in enumerate(vocab)}
    n = len(docs)
    tf = np.zeros((n, len(vocab)))
    for i, d in enumerate(docs):
        for t in _terms(d):
            tf[i, col[t]] += 1
    df = (tf > 0).sum(axis=0)
    idf = np.log((1 + n) / (1 + df)) + 1
    m = tf * idf
    norms = np.linalg.norm(m, axis=1, keepdims=True)
    m = np.divide(m, norms, out=np.zeros_like(m), where=norms > 0)
    q = np.zeros(len(vocab))
    for t in _terms(query):
        if t in col:
            q[col[t]] += 1
    q *= idf
    if not q.any():
        return []
    scores = m @ (q / np.linalg.norm(q))
    order = sorted((i for i in range(n) if scores[i] > 1e-12), key=lambda i: (-round(scores[i], 6), i))
    return [(i, round(float(scores[i]), 6)) for i in order[:k]]


def solve(docs: list[str], query: str, k: int) -> list[tuple[int, float]]:
    return TfIdf(docs).search(query, k)


# Minimal interview version
def minimal(docs, query, k):
    C = [Counter(_terms(d)) for d in docs]
    df = Counter(t for c in C for t in c)
    idf = {t: math.log((1 + len(docs)) / (1 + f)) + 1 for t, f in df.items()}
    V = [_unit({t: n * idf[t] for t, n in c.items()}) for c in C]
    q = _unit({t: n * idf[t] for t, n in Counter(_terms(query)).items() if t in idf})
    s = [(sum(w * v.get(t, 0.0) for t, w in q.items()), i) for i, v in enumerate(V)]
    return [(i, round(x, 6)) for x, i in sorted(s, key=lambda p: (-p[0], p[1])) if x > 0][:k]


def main() -> None:
    docs = ["red apple", "green apple pie", "red red car", "blue sky", "", "apple apple apple"]
    model = TfIdf(docs)
    print(f"idf: {[(t, round(model.idf[t], 4)) for t in sorted(model.idf)]}")
    for q, k in (("red apple", 2), ("red apple", 10), ("apple", 3), ("unicorn", 3), ("", 2), ("red red apple", 3)):
        print(f"search({q!r}, k={k}) -> {model.search(q, k)}")
    print(f"brute force agrees: {all(brute_force(docs, q, 4) == solve(docs, q, 4) for q in ('red apple', 'apple pie sky'))}")
    print(f"minimal agrees: {minimal(docs, 'red apple', 4) == solve(docs, 'red apple', 4)}")


if __name__ == "__main__":
    main()
