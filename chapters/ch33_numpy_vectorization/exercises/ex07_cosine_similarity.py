"""
Exercise 07 — Cosine Similarity and Top-k Retrieval              [Tier: ★ Core]
Chapter 33 · Pattern: row normalisation + matmul · Target time: 15 min

Problem
-------
1. ``cosine_similarity_matrix(A, B)`` returns the (m, n) matrix of cosine similarities between the
   rows of A and the rows of B. A zero vector has similarity 0 with everything (no NaN).
2. ``top_k_similar(query, corpus, k)`` returns ``(indices, scores)`` of the k corpus rows most
   similar to the 1-D ``query``, best first (ties → lower index first).

Examples
--------
>>> cosine_similarity_matrix(np.array([[1., 0.]]), np.array([[2., 0.], [0., 3.], [-1., 0.]])).tolist()
[[1.0, 0.0, -1.0]]

Constraints
-----------
- Similarities lie in [-1, 1] (clip floating-point overshoot).

Hints
-----
- cos(a, b) = a·b / (||a|| ||b||). Normalise rows once, then one matmul gives every pair.
- ``np.linalg.norm(A, axis=1, keepdims=True)``; replace zero norms by 1 before dividing.

Follow-ups
----------
- Cosine vs Euclidean on normalised vectors: ||a-b||^2 = 2 - 2cos(a,b), so rankings agree.
- Why do embedding systems store vectors pre-normalised? (dot product == cosine)
"""
from __future__ import annotations

import numpy as np


def _normalize_rows(X: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def cosine_loop(A, B):
    raise NotImplementedError("TODO")


def cosine_precomputed_norms(A, B):
    raise NotImplementedError("TODO")


def cosine_similarity_matrix(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def top_k_similar(query: np.ndarray, corpus: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    raise NotImplementedError("TODO")


def main() -> None:
    np.set_printoptions(precision=4, suppress=True)
    A = np.array([[1.0, 0.0], [1.0, 1.0], [0.0, 0.0]])
    B = np.array([[2.0, 0.0], [0.0, 3.0], [-1.0, 0.0]])
    S = cosine_similarity_matrix(A, B)
    print("S =\n", S, sep="")
    print("loop agrees:", np.allclose(S, cosine_loop(A, B)))
    print("precomputed-norm loop agrees:", np.allclose(S, cosine_precomputed_norms(A, B)))
    print("zero-vector row is all 0:", np.all(S[2] == 0))

    print("\n== tiny retrieval demo ==")
    vocab = ["cat", "dog", "pet", "car", "road"]
    # hand-made 4-d "embeddings": [animal, vehicle, fluffy, outdoor]
    E = np.array([[0.9, 0.0, 0.8, 0.1],
                  [0.8, 0.0, 0.6, 0.4],
                  [0.7, 0.0, 0.9, 0.0],
                  [0.0, 0.9, 0.0, 0.5],
                  [0.0, 0.6, 0.0, 0.9]])
    q = np.array([1.0, 0.0, 0.7, 0.2])
    idx, sc = top_k_similar(q, E, 3)
    for i, s in zip(idx, sc):
        print(f"  {vocab[i]:<5} {s:.4f}")

    print("\n== cosine vs euclidean on unit vectors ==")
    rng = np.random.default_rng(1)
    X = _normalize_rows(rng.normal(size=(6, 8)))
    cos = X @ X.T
    sq = ((X[:, None] - X[None]) ** 2).sum(-1)
    print("||a-b||^2 == 2 - 2cos:", np.allclose(sq, 2 - 2 * cos))
    print("same nearest neighbour ranking:",
          np.array_equal(np.argsort(-cos[0])[1:], np.argsort(sq[0])[1:]))


if __name__ == "__main__":
    main()
