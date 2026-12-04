"""
Exercise 05 — k-Means with Random and k-means++ Initialisation        [Tier: ★ Core]
Chapter 36 · Pattern: alternating optimisation (Lloyd's algorithm) · Target time: 30 min

Problem
-------
Implement Lloyd's k-means:

- ``init_random(X, k, rng)`` — k distinct data points chosen uniformly;
- ``init_kmeans_pp(X, k, rng)`` — k-means++: first centre uniform, each next centre sampled with
  probability proportional to D(x)², the squared distance to the nearest chosen centre;
- ``kmeans(X, k, init, seed, max_iter, tol)`` returning (centroids, labels, inertia, n_iter),
  where inertia = Σ‖xᵢ − μ_{c(i)}‖². ``init`` is "k-means++", "random" or a (k, d) array of
  starting centroids. An empty cluster is re-seeded at the point farthest from its own centroid;
  several empty clusters in one step get *different* far points.

Examples
--------
>>> X = np.array([[0.0, 0.0], [0.0, 1.0], [10.0, 0.0], [10.0, 1.0]])
>>> c, labels, inertia, _ = kmeans(X, 2, init="k-means++", seed=0)
>>> round(inertia, 4)
1.0

Constraints
-----------
- NumPy only; all randomness from ``np.random.default_rng(seed)``.
- ValueError unless 1 ≤ k ≤ n. Duplicate points are allowed: k-means++ must not divide by
  zero when every remaining point already coincides with a chosen centre.

Approach ladder
---------------
Each Lloyd iteration: assignment O(n·k·d) time, update O(n·d); this implementation's
broadcast distance tensor uses O(n·k·d) memory (the §33.9 expansion trick needs only O(n·k)).
Inertia never increases, so Lloyd's algorithm stops in a local minimum. Inference (assign a
new point): O(k·d).
1. Naive — random init, single run: can converge to a poor local minimum (two centres in one
   blob, one centre covering two blobs).
2. Better — R random restarts, keep the lowest inertia (scikit-learn's n_init): R× the cost.
   Why move up: one unlucky start no longer decides the answer.
3. k-means++ — O(n·k·d) seeding whose expected inertia is within O(log k) of the optimum.
   Why move up: on the demo's 9 blobs it gives lower mean inertia and fewer iterations than
   random init, though not on every seed — so combine it with a few restarts.

Hints
-----
- Assignment step: argmin over the (n, k) squared-distance matrix.
- Update step: mean of the points assigned to each centre.
- Stop when centres move less than tol (or labels stop changing).

Wrong-but-tempting
------------------
- Re-seeding every empty cluster at *the* farthest point: two clusters end up identical.
- Comparing inertia across different k to "pick the best k": inertia always falls as k grows.
- Not standardising features, or running k-means on categorical codes.

Follow-ups
----------
- How do you choose k? (Elbow on inertia, silhouette score, or the downstream task.)
- Why does k-means struggle with elongated or differently-sized clusters? (It implicitly assumes
  spherical, equal-variance clusters — a GMM relaxes this.)
- Mini-batch k-means for large n.
"""
from __future__ import annotations

import numpy as np

TRUE_CENTERS = np.array([[5.0 * i, 5.0 * j] for i in range(3) for j in range(3)])  # 3x3 grid
SIZES = [20, 40, 60] * 3                                                              # uneven blobs


def make_data(seed: int = 0):
    rng = np.random.default_rng(seed)
    X = np.vstack([rng.normal(c, 0.7, size=(s, 2)) for c, s in zip(TRUE_CENTERS, SIZES)])
    return X[rng.permutation(len(X))]


def _sq_dists(X: np.ndarray, C: np.ndarray) -> np.ndarray:
    return ((X[:, None, :] - C[None, :, :]) ** 2).sum(axis=2)


def init_random(X: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
    idx = rng.choice(len(X), size=k, replace=False)
    return X[idx].copy()


def init_kmeans_pp(X: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
    centers = [X[rng.integers(len(X))]]
    d2 = ((X - centers[0]) ** 2).sum(axis=1)
    for _ in range(1, k):
        total = d2.sum()
        if total > 0:
            nxt = X[rng.choice(len(X), p=d2 / total)]
        else:                                   # every point coincides with a centre (duplicates)
            nxt = X[rng.integers(len(X))]
        centers.append(nxt)
        d2 = np.minimum(d2, ((X - nxt) ** 2).sum(axis=1))
    return np.array(centers)


def kmeans(X: np.ndarray, k: int, init: str = "k-means++", seed: int = 0,
           max_iter: int = 100, tol: float = 1e-6):
    X = np.asarray(X, dtype=float)
    if not 1 <= k <= len(X):
        raise ValueError(f"k must be in [1, {len(X)}], got {k}")
    rng = np.random.default_rng(seed)
    if isinstance(init, str):
        C = init_kmeans_pp(X, k, rng) if init == "k-means++" else init_random(X, k, rng)
    else:
        C = np.array(init, dtype=float)
        if C.shape != (k, X.shape[1]):
            raise ValueError("init array must have shape (k, d)")
    labels = np.zeros(len(X), dtype=int)
    n_iter = 0
    for n_iter in range(1, max_iter + 1):
        D = _sq_dists(X, C)
        labels = D.argmin(axis=1)
        new_C = C.copy()
        own = D[np.arange(len(X)), labels]          # each point's distance to its centroid
        far_order = np.argsort(-own, kind="stable")  # farthest first
        n_reseeded = 0
        for j in range(k):
            members = X[labels == j]
            if len(members):
                new_C[j] = members.mean(axis=0)
            else:                                   # empty: next-farthest point, never reused
                new_C[j] = X[far_order[n_reseeded]]
                n_reseeded += 1
        shift = np.sqrt(((new_C - C) ** 2).sum(axis=1)).max()
        C = new_C
        if shift < tol:
            break
    D = _sq_dists(X, C)
    labels = D.argmin(axis=1)
    inertia = float(D[np.arange(len(X)), labels].sum())
    return C, labels, inertia, n_iter


def main() -> None:
    X_dup = np.array([[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [1.0, 1.0]])
    _, lab, inertia, _ = kmeans(X_dup, 3, seed=0)
    print("k=3 on 2 distinct points (k-means++):", lab.tolist(), "inertia:", round(inertia, 4))
    X_line = np.array([[0.0], [1.0], [2.0], [10.0], [11.0], [12.0]])
    C, lab, inertia, _ = kmeans(X_line, 3, init=np.array([[1.0], [100.0], [200.0]]))
    print("two empty clusters at start -> centroids:", sorted(np.round(C[:, 0], 4).tolist()),
          "inertia:", round(inertia, 4))
    X_toy = np.array([[0.0, 0.0], [0.0, 1.0], [10.0, 0.0], [10.0, 1.0]])
    _, lab, inertia, _ = kmeans(X_toy, 2, seed=0)
    print("toy labels:", lab.tolist(), "inertia:", round(inertia, 4))

    X = make_data()
    print("seed | random: inertia iters | k-means++: inertia iters")
    rand_inertias, pp_inertias = [], []
    for seed in range(10):
        _, _, ir, nr = kmeans(X, 9, init="random", seed=seed)
        _, _, ip, npp = kmeans(X, 9, init="k-means++", seed=seed)
        rand_inertias.append(ir)
        pp_inertias.append(ip)
        print(f"  {seed}  | {ir:10.4f} {nr:3d}         | {ip:10.4f} {npp:3d}")
    print(f"mean inertia random={np.mean(rand_inertias):.4f}  k-means++={np.mean(pp_inertias):.4f}")
    print(f"best of 10 random restarts={min(rand_inertias):.4f}  best of 10 k-means++={min(pp_inertias):.4f}")

    best_seed = int(np.argmin(pp_inertias))
    C, _, _, _ = kmeans(X, 9, seed=best_seed)
    order = np.lexsort((C[:, 1], C[:, 0]))
    print("k-means++ centroids (sorted):", np.round(C[order], 4).tolist())

    print("elbow (best of 5 k-means++ runs per k):")
    for k in range(1, 13):
        print(f"  k={k} inertia={min(kmeans(X, k, seed=s)[2] for s in range(5)):.4f}")


if __name__ == "__main__":
    main()
