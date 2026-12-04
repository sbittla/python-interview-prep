"""
Exercise 06 — Pairwise Euclidean Distance Matrix                 [Tier: ★ Core]
Chapter 33 · Pattern: broadcasting / Gram-matrix trick · Target time: 20 min

Problem
-------
Given ``A`` with shape (m, d) and ``B`` with shape (n, d), return the (m, n) matrix ``D`` with
``D[i, j] = ||A[i] - B[j]||_2``. Implement three versions and show they agree:

- ``pairwise_loop``       — double loop (reference)
- ``pairwise_broadcast``  — (m, 1, d) - (1, n, d) broadcasting
- ``pairwise_gram``       — ||a||^2 + ||b||^2 - 2 a.b using one matrix product

Then use it: ``nearest_neighbor(A, B)`` returns, for each row of A, the index of the closest row of B.

Examples
--------
>>> pairwise_gram(np.array([[0., 0.]]), np.array([[3., 4.], [0., 1.]])).tolist()
[[5.0, 1.0]]

Constraints
-----------
- m, n up to a few thousand, d up to a few hundred. Distances must be non-negative and the
  diagonal of ``self_distances(A)`` must be exactly 0. m or n may be 0 (empty result);
  ``nearest_neighbor`` needs n >= 1 (ValueError otherwise). Ties go to the lower index.

Hints
-----
- ``A[:, None, :] - B[None, :, :]`` has shape (m, n, d) — memory O(mnd)!
- ``(A**2).sum(1)[:, None] + (B**2).sum(1)[None, :] - 2 * A @ B.T``.
- Floating-point cancellation can make squared distances slightly negative: clip at 0.

Follow-ups
----------
- How would you do it for 10^6 x 10^6? (chunk rows; or approximate nearest neighbour indexes)
- When is the Gram trick numerically worse? (points far from origin, tiny distances: centre first)
"""
from __future__ import annotations

import numpy as np


def pairwise_loop(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def pairwise_broadcast(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def pairwise_gram(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def self_distances(A: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def nearest_neighbor(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def main() -> None:
    np.set_printoptions(precision=4, suppress=True)
    rng = np.random.default_rng(0)
    A = rng.normal(size=(4, 3))
    B = rng.normal(size=(5, 3))
    D1, D2, D3 = pairwise_loop(A, B), pairwise_broadcast(A, B), pairwise_gram(A, B)
    print("D (4x5) =\n", D3, sep="")
    print("broadcast == loop:", np.allclose(D1, D2))
    print("gram      == loop:", np.allclose(D1, D3))

    print("\n== numerical cancellation ==")
    far = rng.normal(size=(3, 2)) + 1e8      # points far from the origin
    raw = (far ** 2).sum(1)[:, None] + (far ** 2).sum(1)[None, :] - 2 * far @ far.T
    print("raw squared self-distance diagonal is not all zero:", bool(np.any(np.diag(raw) != 0)))
    print("gram vs broadcast far from origin agree:",
          np.allclose(pairwise_gram(far, far), pairwise_broadcast(far, far)))
    centred = far - far.mean(axis=0)
    print("after centring, gram == broadcast:",
          np.allclose(pairwise_gram(centred, centred), pairwise_broadcast(far, far)))
    print("self_distances diagonal:", np.diag(self_distances(A)))

    print("\n== nearest neighbour ==")
    queries = np.array([[0.0, 0.0], [5.0, 5.0], [-3.0, 1.0]])
    points = np.array([[1.0, 1.0], [4.0, 4.0], [-2.0, 0.0], [10.0, 10.0]])
    print("nearest index:", nearest_neighbor(queries, points))
    print("distances    :\n", pairwise_gram(queries, points), sep="")

    print("\n== memory of the broadcast temporary ==")
    m, n, d = 5000, 5000, 512
    print(f"(m, n, d) float64 temp = {m * n * d * 8 / 1e9:.1f} GB ; gram result = {m * n * 8 / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
