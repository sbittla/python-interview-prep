"""
Exercise 05 — Aggregations Along Axes                            [Tier: ★ Core]
Chapter 33 · Pattern: axis reductions / bincount group-by · Target time: 15 min

Problem
-------
1. ``column_summary(X)``: for a 2-D float array that may contain NaN, return a dict with per-column
   ``mean``, ``std`` (population), ``min``, ``max`` ignoring NaNs, plus ``nan_count`` per column.
2. ``row_argmax_value(X)``: for each row return the column index of its max and the max itself.
3. ``group_sum(labels, values, n_groups)``: sum ``values`` per integer label 0..n_groups-1
   (a NumPy "group-by"), groups with no members get 0.
4. ``group_mean(labels, values, n_groups)``: mean per group; empty groups get NaN.

Examples
--------
>>> group_sum(np.array([0, 2, 0]), np.array([1., 5., 3.]), 3).tolist()
[4.0, 0.0, 5.0]
>>> row_argmax_value(np.array([[1, 9, 3], [7, 2, 7]]))[0].tolist()
[1, 0]

Constraints
-----------
- Labels are non-negative ints in [0, n_groups).
- An all-NaN column gives NaN statistics (no RuntimeWarning leaks out); nan_count still counts.

Hints
-----
- ``axis=0`` collapses rows (one result per column); ``axis=1`` collapses columns (one per row).
- ``np.nanmean``/``np.nanstd`` and ``np.isnan(X).sum(axis=0)``.
- ``np.bincount(labels, weights=values, minlength=n_groups)``.
- ``np.take_along_axis`` or ``X[np.arange(n), idx]``.

Follow-ups
----------
- What happens to ``X.sum(axis=0)`` shape vs ``keepdims=True``?
- Why does ``X[idx] += 1`` with repeated indices only add once? (buffered; use ``np.add.at``)
"""
from __future__ import annotations

import warnings

import numpy as np


def column_summary(X: np.ndarray) -> dict:
    raise NotImplementedError("TODO")


def row_argmax_value(X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    raise NotImplementedError("TODO")


def group_sum_loop(labels, values, n_groups):
    raise NotImplementedError("TODO")


def group_sum_masks(labels, values, n_groups):
    raise NotImplementedError("TODO")


def group_sum(labels: np.ndarray, values: np.ndarray, n_groups: int) -> np.ndarray:
    raise NotImplementedError("TODO")


def group_mean(labels: np.ndarray, values: np.ndarray, n_groups: int) -> np.ndarray:
    raise NotImplementedError("TODO")


def main() -> None:
    np.set_printoptions(precision=4, suppress=True)
    X = np.array([[1.0, 2.0, 3.0],
                  [4.0, np.nan, 6.0],
                  [7.0, 8.0, np.nan]])
    print("X =\n", X, sep="")
    print("X.sum(axis=0)          :", X.sum(axis=0), "(NaN poisons the plain sum)")
    print("np.nansum(X, axis=0)   :", np.nansum(X, axis=0))
    print("X.max(axis=0)          :", X.max(axis=0), "(max propagates NaN too)")
    print("np.argmax([1, nan, 3]) :", np.argmax(np.array([1.0, np.nan, 3.0])), "(NaN wins argmax)")
    print("np.nansum(X, axis=1)   :", np.nansum(X, axis=1))
    print("keepdims shape         :", np.nansum(X, axis=1, keepdims=True).shape)
    for k, v in column_summary(X).items():
        print(f"{k:<10}: {v}")

    print("\n== row_argmax_value ==")
    M = np.array([[1, 9, 3], [7, 2, 7], [0, 0, 5]])
    idx, vals = row_argmax_value(M)
    print("argmax per row:", idx, " values:", vals, "(ties -> first index)")
    print("all-NaN column summary:", {k: v.tolist() for k, v in
                                      column_summary(np.array([[np.nan, 1.0], [np.nan, 3.0]])).items()})

    print("\n== group-by with bincount ==")
    rng = np.random.default_rng(7)
    labels = rng.integers(0, 4, size=1_000)
    values = rng.normal(10, 2, size=1_000)
    gs = group_sum(labels, values, 5)   # group 4 is empty
    print("group sums :", gs)
    print("loop agrees:", np.allclose(gs, group_sum_loop(labels, values, 5)))
    print("mask agrees:", np.allclose(gs, group_sum_masks(labels, values, 5)))
    print("group means:", group_mean(labels, values, 5))

    print("\n== the repeated-index trap ==")
    counts = np.zeros(3, dtype=int)
    idx = np.array([0, 0, 2])
    counts[idx] += 1
    print("counts[idx] += 1  ->", counts)
    counts = np.zeros(3, dtype=int)
    np.add.at(counts, idx, 1)
    print("np.add.at         ->", counts)


if __name__ == "__main__":
    main()
