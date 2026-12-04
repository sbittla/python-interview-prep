"""
Exercise 11 — L2 and L1 Regularisation, Tuned by k-Fold CV           [Tier: ★ Core]
Chapter 36 · Pattern: penalised least squares + model selection · Target time: 35 min

Problem
-------
Objective conventions (the intercept b is never penalised):
    ridge:  J(w, b) = (1/n)·‖Xw + b − y‖² + (lam/n)·‖w‖²
    lasso:  J(w, b) = (1/(2n))·‖Xw + b − y‖² + alpha·‖w‖₁           (scikit-learn's scaling)

1. ``ridge_closed_form(X, y, lam)`` → (w, b): centre X and y, solve (XcᵀXc + lam·I) w = Xcᵀyc,
   b = ȳ − x̄·w.
2. ``ridge_gd(X, y, lam, lr, epochs)`` → (w, b): gradient descent on J; must match rung 1.
3. ``soft_threshold(z, t)`` = sign(z)·max(|z| − t, 0).
4. ``lasso_subgradient`` (rung 1), ``lasso_ista`` (rung 2: proximal gradient) and
   ``lasso_cd`` (rung 3: cyclic coordinate descent), each → (w, b).
5. ``alpha_max(X, y)`` = ‖Xcᵀyc‖∞ / n: the smallest alpha whose lasso solution is all zeros.
6. ``kfold_indices(n, k, seed)`` and ``cv_mse(X, y, lam, k, seed)``: mean validation MSE of ridge
   over k folds, standardising with the *training fold's* mean and std (§35.11).

Examples
--------
>>> soft_threshold(np.array([-3.0, 0.5, 2.0]), 1.0).tolist()
[-2.0, 0.0, 1.0]

Constraints
-----------
- NumPy only. lam ≥ 0, alpha ≥ 0.

Approach ladder (lasso)
-----------------------
1. Subgradient descent — use sign(w) as the gradient of |w|: O(n·d) per epoch, but the
   iterates jitter around 0 and are never exactly zero, and it needs a decaying step.
2. ISTA (proximal gradient) — a gradient step on the smooth part, then soft-threshold with
   t = lr·alpha: O(n·d) per epoch, exact zeros, converges with a fixed lr ≤ 1/L where
   L = λ_max(XcᵀXc)/n. Why move up: sparsity appears exactly, no step-size schedule needed.
3. Coordinate descent — minimise J over one wⱼ at a time in closed form
   wⱼ = S(Xⱼᵀrⱼ/n, alpha) / (‖Xⱼ‖²/n), rⱼ the residual without feature j: O(n·d) per sweep, no
   learning rate at all. Why move up: nothing to tune, and each update is exact for its
   coordinate; this is what glmnet and scikit-learn use.
Ridge: closed form O(n·d² + d³); GD O(n·d) per epoch. CV multiplies by k × (grid size).
Inference: O(d) per example.

Hints
-----
- Ridge gradient: ∂J/∂w = (2/n)(Xᵀr + lam·w), ∂J/∂b = (2/n)Σr with r = Xw + b − y.
- Lasso optimality (KKT): wⱼ ≠ 0 ⇒ Xcⱼᵀ(yc − Xc w)/n = alpha·sign(wⱼ); wⱼ = 0 ⇒ |…| ≤ alpha.
- Standardise features before penalising: the penalty treats every coefficient's scale alike.

Wrong-but-tempting
------------------
- Penalising the intercept (adding lam to the bias row of XᵀX): predictions shrink toward 0
  instead of toward ȳ.
- Picking lam by test-set error, or standardising on all rows before CV.
- Expecting L2 to zero out features: it shrinks all coefficients, none to exactly zero.

Follow-ups
----------
- Elastic net: alpha·(ρ‖w‖₁ + (1−ρ)/2·‖w‖²) keeps lasso's sparsity but groups correlated
  features.
- Bayesian view: L2 = Gaussian prior on w, L1 = Laplace prior (MAP estimates).
- With two identical columns ridge splits the weight equally; lasso picks one arbitrarily.
"""
from __future__ import annotations

import numpy as np


def make_data(n: int = 60, d: int = 30, n_informative: int = 5, noise: float = 1.0, seed: int = 0):
    """Few samples, many features, only the first ``n_informative`` features matter."""
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, d))
    w = np.zeros(d)
    w[:n_informative] = np.array([3.0, -2.0, 1.5, -1.0, 0.5])[:n_informative]
    return X, X @ w + 1.0 + noise * rng.normal(size=n), w


def _centre(X, y):
    xm, ym = X.mean(axis=0), y.mean()
    return X - xm, y - ym, xm, ym


def ridge_closed_form(X, y, lam: float):
    Xc, yc, xm, ym = _centre(X, y)
    w = np.linalg.solve(Xc.T @ Xc + lam * np.eye(X.shape[1]), Xc.T @ yc)
    return w, float(ym - xm @ w)


def ridge_gd(X, y, lam: float, lr: float = 0.05, epochs: int = 5000):
    n, d = X.shape
    w, b = np.zeros(d), 0.0
    for _ in range(epochs):
        r = X @ w + b - y
        w = w - lr * (2.0 / n) * (X.T @ r + lam * w)
        b = b - lr * (2.0 / n) * r.sum()
    return w, b


def soft_threshold(z, t: float):
    return np.sign(z) * np.maximum(np.abs(z) - t, 0.0)


def _lipschitz(Xc) -> float:
    return float(np.linalg.eigvalsh(Xc.T @ Xc / len(Xc)).max())


def lasso_subgradient(X, y, alpha: float, epochs: int = 3000):
    Xc, yc, xm, ym = _centre(X, y)
    n = len(y)
    w = np.zeros(X.shape[1])
    for t in range(1, epochs + 1):
        g = Xc.T @ (Xc @ w - yc) / n + alpha * np.sign(w)
        w = w - (0.5 / _lipschitz(Xc) / np.sqrt(t)) * g       # decaying step
    return w, float(ym - xm @ w)


def lasso_ista(X, y, alpha: float, epochs: int = 3000):
    Xc, yc, xm, ym = _centre(X, y)
    n = len(y)
    lr = 1.0 / _lipschitz(Xc)
    w = np.zeros(X.shape[1])
    for _ in range(epochs):
        w = soft_threshold(w - lr * Xc.T @ (Xc @ w - yc) / n, lr * alpha)
    return w, float(ym - xm @ w)


def lasso_cd(X, y, alpha: float, sweeps: int = 200, tol: float = 1e-10):
    Xc, yc, xm, ym = _centre(X, y)
    n, d = Xc.shape
    col_sq = (Xc ** 2).sum(axis=0) / n
    w = np.zeros(d)
    r = yc.copy()                                              # residual yc − Xc w
    for _ in range(sweeps):
        biggest = 0.0
        for j in range(d):
            if col_sq[j] == 0:
                continue                                       # constant column: keep w_j = 0
            rho = Xc[:, j] @ r / n + col_sq[j] * w[j]          # Xjᵀ r_j / n
            new = soft_threshold(rho, alpha) / col_sq[j]
            if new != w[j]:
                r -= Xc[:, j] * (new - w[j])
                biggest = max(biggest, abs(new - w[j]))
                w[j] = new
        if biggest < tol:
            break
    return w, float(ym - xm @ w)


def alpha_max(X, y) -> float:
    Xc, yc, _, _ = _centre(X, y)
    return float(np.abs(Xc.T @ yc).max() / len(y))


def kfold_indices(n: int, k: int, seed: int = 0):
    if not 2 <= k <= n:
        raise ValueError("need 2 <= k <= n")
    folds = np.array_split(np.random.default_rng(seed).permutation(n), k)
    return [(np.concatenate(folds[:i] + folds[i + 1:]), folds[i]) for i in range(k)]


def cv_mse(X, y, lam: float, k: int = 5, seed: int = 0) -> float:
    errs = []
    for tr, va in kfold_indices(len(y), k, seed):
        mu, sd = X[tr].mean(axis=0), X[tr].std(axis=0)
        sd[sd == 0] = 1.0
        w, b = ridge_closed_form((X[tr] - mu) / sd, y[tr], lam)
        errs.append(np.mean(((X[va] - mu) / sd @ w + b - y[va]) ** 2))
    return float(np.mean(errs))


def main() -> None:
    X, y, w_true = make_data()
    w_cf, b_cf = ridge_closed_form(X, y, lam=5.0)
    w_gd, b_gd = ridge_gd(X, y, lam=5.0)
    print("ridge GD matches closed form:", bool(np.allclose(np.r_[w_gd, b_gd], np.r_[w_cf, b_cf], atol=1e-6)))
    w_ols, b_ols = ridge_closed_form(X, y, lam=0.0)
    w_ls = np.linalg.lstsq(np.hstack([X, np.ones((len(y), 1))]), y, rcond=None)[0]
    print("lam=0 equals ordinary least squares:", bool(np.allclose(np.r_[w_ols, b_ols], w_ls)))
    for lam in (0.0, 1.0, 10.0, 100.0, 1e6):
        w, b = ridge_closed_form(X, y, lam)
        print(f"  ridge lam={lam:<9g} ||w||={np.linalg.norm(w):.4f}  b={b:.4f}  exact zeros={int((w == 0).sum())}")
    print(f"  mean of y = {y.mean():.4f}")

    a = 0.3
    w_sg, _ = lasso_subgradient(X, y, a)
    w_is, b_is = lasso_ista(X, y, a)
    w_cd, b_cd = lasso_cd(X, y, a)
    print(f"lasso alpha={a}: exact zeros  subgradient={int((w_sg == 0).sum())}  "
          f"ISTA={int((w_is == 0).sum())}  coordinate descent={int((w_cd == 0).sum())}  (of {X.shape[1]})")
    print("  smallest |w_j| from subgradient:", f"{np.abs(w_sg).min():.2e}")
    print("  ISTA matches coordinate descent:", bool(np.allclose(w_is, w_cd, atol=1e-6)))
    print("  nonzero features (CD):", np.flatnonzero(w_cd).tolist())
    print("  first 5 coefficients (CD):", np.round(w_cd[:5], 4).tolist(), " true:", w_true[:5].tolist())
    Xc, yc, _, _ = _centre(X, y)
    corr = Xc.T @ (yc - Xc @ w_cd) / len(y)
    nz = w_cd != 0
    kkt = np.allclose(corr[nz], a * np.sign(w_cd[nz]), atol=1e-6) and np.all(np.abs(corr[~nz]) <= a + 1e-9)
    print("  KKT conditions hold:", bool(kkt))
    am = alpha_max(X, y)
    print(f"alpha_max={am:.4f}: nonzeros at 1.001*alpha_max={int((lasso_cd(X, y, 1.001 * am)[0] != 0).sum())}, "
          f"at 0.99*alpha_max={int((lasso_cd(X, y, 0.99 * am)[0] != 0).sum())}")

    # Choose ridge lam by 5-fold CV on the training set, score once on a fresh test set.
    X_te, y_te, _ = make_data(n=1000, seed=1)
    grid = [0.01, 0.1, 1.0, 3.0, 10.0, 30.0, 100.0]
    scores = {lam: cv_mse(X, y, lam) for lam in grid}
    for lam, s in scores.items():
        print(f"  5-fold CV lam={lam:<6g} mse={s:.4f}")
    best = min(grid, key=lambda lam: (scores[lam], lam))
    mu, sd = X.mean(axis=0), X.std(axis=0)

    def test_mse(lam):
        w, b = ridge_closed_form((X - mu) / sd, y, lam)
        return float(np.mean(((X_te - mu) / sd @ w + b - y_te) ** 2))

    print(f"chosen lam={best}: test mse={test_mse(best):.4f}  vs lam=0.01 (almost OLS): {test_mse(0.01):.4f}")


if __name__ == "__main__":
    main()
