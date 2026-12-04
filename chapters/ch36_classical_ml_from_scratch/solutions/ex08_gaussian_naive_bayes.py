"""
Exercise 08 — Naive Bayes: Gaussian and Multinomial                   [Tier: ★ Core]
Chapter 36 · Pattern: generative classifier in log space · Target time: 20 min

Problem
-------
Implement Gaussian naive Bayes for continuous features.

- ``fit(X, y, var_smoothing)`` → dict with ``classes``, ``log_prior`` (C,), ``mean`` (C, d),
  ``var`` (C, d). Add ``var_smoothing * max(feature variance)`` to every variance.
- ``joint_log_likelihood(model, X)`` → (n, C) matrix of log p(c) + Σ_j log N(x_j; μ_cj, σ²_cj).
- ``predict_proba(model, X)`` — normalise with log-sum-exp; ``predict(model, X)``.
- ``fit_multinomial(counts, y, alpha)`` / ``predict_multinomial(model, counts)`` for word-count
  features: log P(w | c) = log((N_cw + α) / (N_c + α·V)) (Laplace smoothing when α = 1).

Examples
--------
>>> X = np.array([[0.0], [0.2], [5.0], [5.2]]); y = np.array([0, 0, 1, 1])
>>> predict(fit(X, y), np.array([[0.1], [4.9]])).tolist()
[0, 1]

Constraints
-----------
- NumPy only. Never multiply raw probabilities (underflow); work in log space.

Approach ladder
---------------
1. Naive — multiply d Gaussian densities per class: underflows to 0 for moderate d, giving 0/0.
2. Log space — sum log densities; O(n·C·d) prediction, O(n·d) training (one pass for means and
   variances). Normalise with log-sum-exp.
   Why move up: rung 1 returns 0 for every class, so argmax is meaningless.
3. Smoothing — add a small fraction of the largest variance. A feature constant within a class
   has σ² = 0, and its log density −½log(0) − (x−μ)²/0 is +inf − inf = NaN; np.argmax treats NaN
   as the maximum, so that class silently wins (main shows it). The multinomial analogue is
   α > 0: without it one unseen word gives log 0 = −inf and vetoes the class.
Training: one pass, O(n·d) time, O(C·d) parameters. Inference: O(C·d) per example.

Hints
-----
- log N(x; μ, σ²) = −½ log(2πσ²) − (x − μ)² / (2σ²).
- logsumexp(a) = m + log Σ exp(a − m) with m = max(a).

Wrong-but-tempting
------------------
- Multiplying probabilities (underflow) or adding log densities without the −½log(2πσ²) term
  (wrong when classes have different variances).
- α = 0 in multinomial NB: one unseen word vetoes a class (main shows the flip).
- A class with a single training example: its variance is 0 in every feature, so even with
  var_smoothing its density is a near-spike: a point 0.5 away from it goes to the other
  class (tests show this). Collect more data or use a larger var_smoothing.

Follow-ups
----------
- The "naive" assumption is conditional independence of features given the class. Why does NB
  still classify well when it is violated? (Decision only needs the argmax to be right, even if the
  probabilities are poorly calibrated.)
- Gaussian NB has a quadratic decision boundary; with shared variances it becomes linear (like LDA).
"""
from __future__ import annotations

import numpy as np


def make_data(n_per: int = 100, seed: int = 0):
    rng = np.random.default_rng(seed)
    means = np.array([[0.0, 0.0, 0.0], [2.0, 2.0, 0.0], [0.0, 3.0, 2.0]])
    scales = np.array([[1.0, 0.5, 1.0], [0.7, 1.0, 1.0], [1.0, 1.0, 0.5]])
    X = np.vstack([rng.normal(m, s, size=(n_per, 3)) for m, s in zip(means, scales)])
    y = np.repeat(np.arange(3), n_per)
    perm = rng.permutation(len(y))
    return X[perm], y[perm]


def fit(X: np.ndarray, y: np.ndarray, var_smoothing: float = 1e-9) -> dict:
    classes = np.unique(y)
    eps = var_smoothing * X.var(axis=0).max()
    if eps == 0.0:                       # every feature constant: fall back to an absolute floor
        eps = var_smoothing
    mean = np.array([X[y == c].mean(axis=0) for c in classes])
    var = np.array([X[y == c].var(axis=0) for c in classes]) + eps
    prior = np.array([np.mean(y == c) for c in classes])
    return {"classes": classes, "log_prior": np.log(prior), "mean": mean, "var": var}


def joint_log_likelihood(model: dict, X: np.ndarray) -> np.ndarray:
    mu, var = model["mean"], model["var"]                         # (C, d)
    diff = X[:, None, :] - mu[None, :, :]                          # (n, C, d)
    ll = -0.5 * np.log(2 * np.pi * var)[None] - diff ** 2 / (2 * var[None])
    return model["log_prior"][None, :] + ll.sum(axis=2)


def _logsumexp(a: np.ndarray, axis: int = 1) -> np.ndarray:
    m = a.max(axis=axis, keepdims=True)
    return m + np.log(np.exp(a - m).sum(axis=axis, keepdims=True))


def predict_proba(model: dict, X: np.ndarray) -> np.ndarray:
    jll = joint_log_likelihood(model, X)
    return np.exp(jll - _logsumexp(jll))


def predict(model: dict, X: np.ndarray) -> np.ndarray:
    return model["classes"][np.argmax(joint_log_likelihood(model, X), axis=1)]


def fit_multinomial(counts: np.ndarray, y: np.ndarray, alpha: float = 1.0) -> dict:
    """counts: (n, V) non-negative word counts."""
    classes = np.unique(y)
    N = np.array([counts[y == c].sum(axis=0) for c in classes], dtype=float)   # (C, V)
    with np.errstate(divide="ignore"):                                         # alpha=0 -> log 0
        log_lik = np.log(N + alpha) - np.log(N.sum(axis=1, keepdims=True) + alpha * counts.shape[1])
    prior = np.array([np.mean(y == c) for c in classes])
    return {"classes": classes, "log_prior": np.log(prior), "log_lik": log_lik}


def predict_multinomial(model: dict, counts: np.ndarray) -> np.ndarray:
    with np.errstate(invalid="ignore"):                                        # 0 * -inf = nan
        jll = model["log_prior"] + np.nan_to_num(counts @ model["log_lik"].T, nan=-np.inf)
    return model["classes"][np.argmax(jll, axis=1)]


def main() -> None:
    X, y = make_data()
    X_tr, y_tr, X_te, y_te = X[:240], y[:240], X[240:], y[240:]
    model = fit(X_tr, y_tr)
    print("priors:", np.round(np.exp(model["log_prior"]), 4).tolist())
    print("class means:")
    for c, m in zip(model["classes"], model["mean"]):
        print(f"  class {c}: {np.round(m, 4).tolist()}")
    print(f"train acc={np.mean(predict(model, X_tr) == y_tr):.4f} test acc={np.mean(predict(model, X_te) == y_te):.4f}")
    P = predict_proba(model, X_te[:3])
    print("first 3 test probabilities:", np.round(P, 4).tolist(), "rows sum to 1:", bool(np.allclose(P.sum(1), 1)))

    # Underflow: 1000 features of densities below 1
    rng = np.random.default_rng(1)
    Xw = rng.normal(size=(20, 1000))
    yw = np.r_[np.zeros(10, int), np.ones(10, int)]
    Xw[yw == 1] += 0.5
    mw = fit(Xw, yw)
    x = Xw[:1]
    dens = np.exp(-0.5 * np.log(2 * np.pi * mw["var"]) - (x - mw["mean"]) ** 2 / (2 * mw["var"]))
    print("naive product of 1000 densities per class:", [f"{v:.3g}" for v in np.prod(dens, axis=1)])
    print("log-space joint log-likelihoods:", np.round(joint_log_likelihood(mw, x), 4).tolist())

    # Constant feature inside one class -> zero variance without smoothing
    Xc = np.array([[1.0, 0.0], [1.0, 1.0], [3.0, 0.5], [4.0, 0.7]])
    yc = np.array([0, 0, 1, 1])
    q = np.array([[3.5, 0.6]])                       # clearly class 1
    with np.errstate(divide="ignore", invalid="ignore"):
        raw = fit(Xc, yc, var_smoothing=0.0)
        print("no smoothing, class-0 var:", raw["var"][0].tolist(),
              "jll:", np.round(joint_log_likelihood(raw, q), 4).tolist(),
              "predict:", predict(raw, q).tolist(), "(NaN class wins)")
    sm = fit(Xc, yc, var_smoothing=1e-2)
    print("with smoothing: jll:", np.round(joint_log_likelihood(sm, q), 4).tolist(),
          "predict:", predict(sm, q).tolist())

    # Multinomial NB on word counts; vocabulary: [free, win, money, meeting, lunch, report]
    docs = np.array([[3, 2, 2, 1, 0, 0], [2, 3, 1, 0, 1, 0], [2, 1, 3, 0, 0, 1],   # spam
                     [0, 0, 0, 3, 2, 2], [0, 0, 1, 2, 1, 3], [0, 0, 0, 2, 3, 1]])  # ham
    labels = np.array([1, 1, 1, 0, 0, 0])
    query = np.array([[1, 0, 0, 3, 2, 2]])   # a ham-like email that says "free" once
    for alpha in (0.0, 1.0):
        mnb = fit_multinomial(docs, labels, alpha)
        print(f"multinomial alpha={alpha}: predict {predict_multinomial(mnb, query).tolist()}")


if __name__ == "__main__":
    main()
