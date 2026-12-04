"""
Exercise 06 — Word Embeddings from Co-occurrence + SVD            [Tier: ◆ Extended]
Chapter 38 · Pattern: count-based embeddings / matrix factorisation · Target time: 35 min

Problem
-------
Learn small word vectors from ``data/corpus.txt`` without any neural network:

1. ``build_vocab(sentences, min_count)``: words with count >= ``min_count``, sorted
   alphabetically -> ids.
2. ``cooccurrence(sentences, vocab, window)``: symmetric matrix ``C[i, j]`` = sum over
   co-occurrences within ``window`` positions of ``1 / distance``.
3. ``ppmi(C)``: positive pointwise mutual information
   ``max(0, log(P(i,j) / (P(i) P(j))))`` (0 where ``C`` is 0).
4. ``svd_embeddings(M, k)``: ``U[:, :k] * sqrt(S[:k])``, with each column's sign fixed so
   its largest-magnitude entry is positive (SVD signs are otherwise arbitrary), rows
   L2-normalised.
5. ``nearest(word, k)``: the k most cosine-similar other words.

Words used in the same contexts ("the ___ sleeps in the barn") end up close together —
the distributional hypothesis. Neural word vectors exploit the same signal: skip-gram with
negative sampling implicitly factorises a shifted PMI matrix (Levy and Goldberg, 2014).

Examples
--------
>>> nearest(E, vocab, "cat", 3)   # doctest: +SKIP
[('goat', 0.9...), ('rabbit', ...), ...]

Constraints
-----------
- Deterministic (no random init; SVD sign fixed).

Hints
-----
- ``P(i,j) = C / C.sum()``, ``P(i) = C.sum(1) / C.sum()``; use ``np.errstate`` around the log.
- ``np.linalg.svd(M)`` returns ``U, S, Vt`` with S sorted descending.

Approach ladder
---------------
Rungs to implement (complexities and reasoning: see the manuscript / solutions):
- Brute force
- Improved
- Compressed

Wrong but tempting
------------------
- Comparing raw count rows with Euclidean distance (frequent words are far from all).
- Forgetting the SVD sign ambiguity: vectors flip sign between libraries/runs.
- Not masking the log: a word with no co-occurrences gives 0/0 = NaN, and ``np.maximum``
  propagates NaN (a zero cell alone gives -inf, which the max does clip to 0).

Follow-ups
----------
- Why do learned (neural) embeddings beat this? (Scale, subword info, contextual vectors.)
- Static vs contextual embeddings: "bank" gets one vector here, many in a transformer.
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent.parent / "data" / "corpus.txt"


def tokenize(sentence: str) -> list[str]:
    return re.findall(r"[a-z]+", sentence.lower())


def build_vocab(sentences: list[str], min_count: int = 1) -> dict[str, int]:
    raise NotImplementedError("TODO")


def cooccurrence(sentences: list[str], vocab: dict[str, int], window: int = 2) -> np.ndarray:
    raise NotImplementedError("TODO")


def ppmi(C: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def svd_embeddings(M: np.ndarray, k: int) -> np.ndarray:
    raise NotImplementedError("TODO")


def nearest(E: np.ndarray, vocab: dict[str, int], word: str, k: int = 5) -> list[tuple[str, float]]:
    raise NotImplementedError("TODO")


def main() -> None:
    sentences = DATA.read_text(encoding="utf-8").splitlines()
    vocab = build_vocab(sentences, min_count=2)
    C = cooccurrence(sentences, vocab, window=2)
    M = ppmi(C)
    E = svd_embeddings(M, k=12)
    print(f"vocab: {len(vocab)} words  C nonzeros: {int((C > 0).sum())}  E shape: {E.shape}")
    print(f"C symmetric: {np.allclose(C, C.T)}  PPMI min: {M.min():.1f}")
    for w in ["cat", "bread", "train", "laptop", "cooks"]:
        print(f"nearest({w!r}): {nearest(E, vocab, w, 4)}")

    groups = {"animal": ["cat", "dog", "horse", "rabbit", "goat"],
              "food": ["bread", "rice", "soup", "cheese", "pasta"],
              "vehicle": ["car", "bus", "train", "truck", "bicycle"],
              "computer": ["laptop", "server", "keyboard", "printer", "router"]}
    label = {w: g for g, ws in groups.items() for w in ws}

    def unit_rows(X: np.ndarray) -> np.ndarray:
        return X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-12)

    def precision_at_4(V: np.ndarray) -> float:
        hits = sum(label.get(n) == label[w] for w in sorted(label) for n, _ in nearest(V, vocab, w, 4))
        return hits / (4 * len(label))

    print(f"\nsame-category precision@4 over {len(label)} nouns:")
    print(f"  raw co-occurrence rows ({len(vocab)} dims): {precision_at_4(unit_rows(C)):.3f}")
    print(f"  PPMI rows ({len(vocab)} dims):              {precision_at_4(unit_rows(M)):.3f}")
    for k in (12, 48):
        print(f"  PPMI + SVD (k={k} dims):            {precision_at_4(svd_embeddings(M, k)):.3f}")


if __name__ == "__main__":
    main()
