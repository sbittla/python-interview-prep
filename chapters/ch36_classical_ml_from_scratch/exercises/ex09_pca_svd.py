"""
Exercise 09 — PCA via SVD                                             [Tier: ★ Core]
Chapter 36 · Pattern: centre, factorise, project · Target time: 25 min

Problem
-------
Implement principal component analysis.

- ``pca_svd(X, k)`` → dict with ``mean`` (d,), ``components`` (k, d) with orthonormal rows,
  ``explained_variance`` (k,) (sample variance along each component, ddof=1) and
  ``explained_variance_ratio`` (k,) (share of the *total* variance). Use the thin SVD of the
  centred data. Fix the sign of each component so its largest-|·| entry is positive.
- ``pca_eig(X, k)`` — the same result from the eigendecomposition of the covariance matrix.
- ``transform(model, X)`` → (n, k) scores; ``inverse_transform(model, Z)`` → (n, d).
- ``top_k_power(X, k, iters, seed)`` — top-k components by subspace (block power) iteration.
- ``choose_k(ratios, threshold)`` — smallest k whose cumulative explained ratio ≥ threshold.

Examples
--------
>>> X = np.array([[1.0, 1.0], [2.0, 2.0], [3.0, 3.0]])
>>> np.round(pca_svd(X, 1)["components"], 4).tolist()
[[0.7071, 0.7071]]

Constraints
-----------
- NumPy only. n ≥ 2. ValueError unless 1 ≤ k ≤ min(n, d).
- Constant data (zero total variance): explained_variance_ratio is all zeros, not NaN.

Hints
-----
- Centre with the *training* mean and reuse it in ``transform`` (fitting PCA on train+test is
  leakage, §35.11).
- eigh returns eigenvalues in *ascending* order.
- Singular vectors are defined up to sign; normalise before comparing two methods.

Wrong-but-tempting
------------------
- Forgetting to centre: the first "component" then points at the mean, not along the spread.
- Mixing units: a feature in metres next to one in millimetres; standardise when units differ.
- Using U instead of Vᵀ (U holds the per-sample scores divided by S, not the directions).

Follow-ups
----------
- Whitening: divide the scores by sqrt(explained_variance).
- PCA = minimum reconstruction error (Eckart–Young): no rank-k projection does better.
- Kernel PCA / t-SNE / UMAP for non-linear structure.
"""
from __future__ import annotations

import numpy as np


def make_data(n: int = 200, seed: int = 0):
    """5-D points that mostly live on a 2-D plane, plus small isotropic noise."""
    rng = np.random.default_rng(seed)
    latent = rng.normal(size=(n, 2)) * np.array([3.0, 1.0])
    basis = np.linalg.qr(rng.normal(size=(5, 2)))[0].T            # (2, 5) orthonormal rows
    return latent @ basis + 0.1 * rng.normal(size=(n, 5)) + np.array([5.0, -2.0, 0.0, 1.0, 3.0])


def _check_k(X: np.ndarray, k: int) -> None:
    n, d = X.shape
    if n < 2:
        raise ValueError("need at least 2 samples")
    if not 1 <= k <= min(n, d):
        raise ValueError(f"k must be in [1, {min(n, d)}], got {k}")


def _fix_signs(V: np.ndarray) -> np.ndarray:
    idx = np.argmax(np.abs(V), axis=1)
    signs = np.sign(V[np.arange(len(V)), idx])
    signs[signs == 0] = 1.0
    return V * signs[:, None]


def _ratio(var_k: np.ndarray, total: float) -> np.ndarray:
    return var_k / total if total > 0 else np.zeros_like(var_k)


def pca_svd(X: np.ndarray, k: int) -> dict:
    raise NotImplementedError("TODO")


def pca_eig(X: np.ndarray, k: int) -> dict:
    raise NotImplementedError("TODO")


def transform(model: dict, X: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def inverse_transform(model: dict, Z: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def top_k_power(X: np.ndarray, k: int, iters: int = 100, seed: int = 0) -> np.ndarray:
    """Subspace iteration on XcᵀXc without forming it; returns (k, d) sign-fixed components."""
    raise NotImplementedError("TODO")


def choose_k(ratios: np.ndarray, threshold: float) -> int:
    raise NotImplementedError("TODO")


def main() -> None:
    X = make_data()
    full = pca_svd(X, 5)
    print("explained variance ratio:", np.round(full["explained_variance_ratio"], 4).tolist())
    print("cumulative:", np.round(np.cumsum(full["explained_variance_ratio"]), 4).tolist())
    print("k for 99% variance:", choose_k(full["explained_variance_ratio"], 0.99))

    svd2, eig2 = pca_svd(X, 2), pca_eig(X, 2)
    print("SVD and covariance-eig components agree:",
          bool(np.allclose(svd2["components"], eig2["components"])))
    print("power iteration agrees:", bool(np.allclose(top_k_power(X, 2), svd2["components"], atol=1e-8)))
    print("components orthonormal:", bool(np.allclose(svd2["components"] @ svd2["components"].T, np.eye(2))))

    for k in range(1, 6):
        m = pca_svd(X, k)
        err = np.mean((X - inverse_transform(m, transform(m, X))) ** 2)
        print(f"  k={k} reconstruction mse={err:.6f}")

    # Pitfall: forgetting to centre. The top right-singular vector of raw X tracks the mean.
    raw_top = _fix_signs(np.linalg.svd(X, full_matrices=False)[2][:1])[0]
    mean_dir = X.mean(axis=0) / np.linalg.norm(X.mean(axis=0))
    print(f"|cos(uncentred top direction, mean)| = {abs(raw_top @ mean_dir):.4f}")
    print(f"|cos(centred top direction, mean)|   = {abs(svd2['components'][0] @ mean_dir):.4f}")

    # Ill-conditioning: one direction has variance ~1e-18 relative to ~1.
    rng = np.random.default_rng(1)
    Z = rng.normal(size=(500, 2)) * np.array([1.0, 1e-9])
    R = np.linalg.qr(rng.normal(size=(2, 2)))[0]
    Xi = Z @ R.T
    true_small = Z[:, 1].var(ddof=1)
    print(f"true smallest variance      : {true_small:.4e}")
    print(f"via SVD of centred data     : {pca_svd(Xi, 2)['explained_variance'][1]:.4e}")
    print(f"via eigh of covariance      : {pca_eig(Xi, 2)['explained_variance'][1]:.4e}")

    try:
        pca_svd(X[:3], 4)
    except ValueError as exc:
        print("k > min(n, d):", exc)
    const = pca_svd(np.ones((4, 3)), 2)
    print("constant data ratios:", const["explained_variance_ratio"].tolist())


if __name__ == "__main__":
    main()
