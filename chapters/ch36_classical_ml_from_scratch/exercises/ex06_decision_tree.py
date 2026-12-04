"""
Exercise 06 — Decision Tree Classifier (Entropy / Gini)               [Tier: ★ Core]
Chapter 36 · Pattern: greedy recursive partitioning · Target time: 40 min

Problem
-------
Build a CART-style binary classification tree on numeric features.

- ``entropy(y)`` = −Σ p_c log₂ p_c and ``gini(y)`` = 1 − Σ p_c²;
- ``information_gain(y, left_mask, criterion)`` = impurity(parent) − weighted child impurity;
- ``best_split(X, y, criterion)`` → (feature, threshold, gain) or None. Candidate thresholds are
  midpoints between consecutive distinct sorted values; the split is ``x[f] <= threshold``. Ties:
  the first (lowest feature, then lowest threshold) best split wins;
- ``build_tree(X, y, max_depth, min_samples_split, criterion)`` returning nested dicts
  (leaf: {"leaf": True, "value": cls, "counts": [...]}; internal: {"feature", "threshold",
  "left", "right", "gain"});
- ``predict(tree, X)`` and ``tree_to_lines(tree, feature_names)`` for printing.

Examples
--------
>>> round(entropy(np.array([0, 0, 1, 1])), 4), round(gini(np.array([0, 0, 1, 1])), 4)
(1.0, 0.5)

Constraints
-----------
- NumPy only. Integer labels 0..C−1. Stop when depth == max_depth, the node is pure,
  it has fewer than min_samples_split samples, or no split has positive gain.

Hints
-----
- Prefix counts: one-hot the labels in sorted order and take a cumulative sum.
- Only positions where x_sorted[i] < x_sorted[i+1] are valid split points.
- Information gain with entropy is the same as mutual information between the split and the label.

Wrong-but-tempting
------------------
- Using every sample value as a threshold *including* between equal values: a "split" that
  separates identical x values is impossible to apply at prediction time.
- Growing to purity and reporting training accuracy (main: depth 12 → train 1.00, test 0.84).
- Choosing splits by accuracy (misclassification rate) instead of impurity: it is flat for many
  splits that clearly improve the node.

Follow-ups
----------
- Why do unpruned trees overfit? (Each leaf can isolate one sample.) Remedies: max_depth,
  min_samples_leaf, cost-complexity pruning, or ensembles (Exercise 07).
- Regression trees: replace impurity with variance (MSE) and leaves with the mean.
- Entropy vs Gini: both are concave and usually give similar accuracy, but the chosen splits can
  differ (main: the root thresholds are 6.005 vs 3.915). Gini avoids a log.
"""
from __future__ import annotations

import numpy as np


def make_data(n: int = 300, seed: int = 0):
    """Two features in [0, 10]; label 1 iff x0 > 6, or x0 > 2 and x1 > 5 (plus 5% label noise)."""
    rng = np.random.default_rng(seed)
    X = np.round(rng.uniform(0, 10, size=(n, 2)), 2)
    y = ((X[:, 0] > 6) | ((X[:, 0] > 2) & (X[:, 1] > 5))).astype(int)
    flip = rng.random(n) < 0.05
    y[flip] = 1 - y[flip]
    return X, y


def entropy(y: np.ndarray) -> float:
    raise NotImplementedError("TODO")


def gini(y: np.ndarray) -> float:
    raise NotImplementedError("TODO")


IMPURITY = {"entropy": entropy, "gini": gini}


def information_gain(y: np.ndarray, left_mask: np.ndarray, criterion: str = "entropy") -> float:
    raise NotImplementedError("TODO")


def best_split_brute(X: np.ndarray, y: np.ndarray, criterion: str = "entropy"):
    raise NotImplementedError("TODO")


def _impurity_from_counts(counts: np.ndarray, criterion: str) -> np.ndarray:
    """counts: (m, C) class counts -> (m,) impurity."""
    tot = counts.sum(axis=1, keepdims=True)
    p = counts / np.maximum(tot, 1)
    if criterion == "gini":
        return 1.0 - (p ** 2).sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        logs = np.where(p > 0, np.log2(np.where(p > 0, p, 1.0)), 0.0)
    return -(p * logs).sum(axis=1)


def best_split(X: np.ndarray, y: np.ndarray, criterion: str = "entropy", features=None):
    """Sorted-sweep split search. ``features`` optionally restricts the candidate features."""
    raise NotImplementedError("TODO")


def _leaf(y: np.ndarray, n_classes: int) -> dict:
    counts = np.bincount(y, minlength=n_classes)
    return {"leaf": True, "value": int(counts.argmax()), "counts": counts.tolist()}


def build_tree(X: np.ndarray, y: np.ndarray, max_depth: int = 3, min_samples_split: int = 2,
               criterion: str = "entropy", depth: int = 0, n_classes: int | None = None) -> dict:
    raise NotImplementedError("TODO")


def predict_one(tree: dict, x: np.ndarray) -> int:
    raise NotImplementedError("TODO")


def predict(tree: dict, X: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def tree_to_lines(tree: dict, feature_names, indent: str = "") -> list[str]:
    raise NotImplementedError("TODO")


def main() -> None:
    print("entropy/gini of [0,0,1,1]:", round(entropy(np.array([0, 0, 1, 1])), 4),
          round(gini(np.array([0, 0, 1, 1])), 4))
    print("entropy/gini of [0,0,0,1]:", round(entropy(np.array([0, 0, 0, 1])), 4),
          round(gini(np.array([0, 0, 0, 1])), 4))
    print("entropy/gini of pure [1,1,1]:", round(entropy(np.array([1, 1, 1])), 4),
          round(gini(np.array([1, 1, 1])), 4))

    X, y = make_data()
    X_tr, y_tr, X_te, y_te = X[:200], y[:200], X[200:], y[200:]
    for crit in ("entropy", "gini"):
        fast, slow = best_split(X_tr, y_tr, crit), best_split_brute(X_tr, y_tr, crit)
        print(f"{crit}: sweep split={fast[0]}, {fast[1]:.4f}, gain={fast[2]:.4f} | "
              f"brute agrees: {fast[0] == slow[0] and np.isclose(fast[1], slow[1])}")

    tree = build_tree(X_tr, y_tr, max_depth=3, criterion="entropy")
    print("learned tree (entropy, max_depth=3):")
    for line in tree_to_lines(tree, ["x0", "x1"]):
        print("  " + line)
    for crit in ("entropy", "gini"):
        for depth in (1, 2, 3, 5, 12):
            t = build_tree(X_tr, y_tr, max_depth=depth, criterion=crit)
            tr = np.mean(predict(t, X_tr) == y_tr)
            te = np.mean(predict(t, X_te) == y_te)
            print(f"  {crit:7s} depth={depth:2d} train acc={tr:.4f} test acc={te:.4f}")


if __name__ == "__main__":
    main()
