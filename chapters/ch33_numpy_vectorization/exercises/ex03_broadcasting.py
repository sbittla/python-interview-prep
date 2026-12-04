"""
Exercise 03 — Broadcasting Rules                                 [Tier: ★ Core]
Chapter 33 · Pattern: broadcasting · Target time: 15 min

Problem
-------
1. ``broadcast_shape(s1, s2)``: implement NumPy's broadcasting rule for two shapes (tuples).
   Return the result shape, or raise ``ValueError`` if they are incompatible.
2. ``standardize_columns(X)``: return ``(X - mean) / std`` per column of a 2-D array; constant
   columns become all zeros (no division warnings, and no garbage from rounding: a column of
   three 0.1s has a computed std of about 1.4e-17, not 0; whether rounding leaves exactly 0
   depends on n).
3. ``outer_op(a, b, op)``: for 1-D ``a`` (len m) and ``b`` (len n) return the (m, n) table
   ``op(a[i], b[j])`` using broadcasting. ``op`` is a NumPy ufunc such as ``np.add``.

Examples
--------
>>> broadcast_shape((3, 1), (1, 4))
(3, 4)
>>> broadcast_shape((8, 1, 6, 1), (7, 1, 5))
(8, 7, 6, 5)
>>> outer_op(np.array([1, 2]), np.array([10, 20, 30]), np.add).tolist()
[[11, 21, 31], [12, 22, 32]]

Constraints
-----------
- Shapes have length 0..8; dimensions are non-negative ints.

Hints
-----
- Right-align the shapes; pad the shorter one with leading 1s.
- Two dims are compatible if they are equal or one of them is 1. The result is the max (or 0 when
  the other is 1 and this one is 0).
- ``a[:, None]`` has shape (m, 1); ``b[None, :]`` has shape (1, n).

Follow-ups
----------
- Why does ``(3,) + (3, 1)`` give (3, 3) and not an error? Many bugs come from this.
- What does ``keepdims=True`` buy you when normalising rows?
"""
from __future__ import annotations

import numpy as np


def broadcast_shape(s1: tuple, s2: tuple) -> tuple:
    raise NotImplementedError("TODO")


def standardize_columns(X: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def outer_op_tile(a, b, op):
    raise NotImplementedError("TODO")


def outer_op_loop(a, b, op):
    raise NotImplementedError("TODO")


def outer_op(a: np.ndarray, b: np.ndarray, op) -> np.ndarray:
    raise NotImplementedError("TODO")


def main() -> None:
    np.set_printoptions(precision=4, suppress=True)
    print("== broadcast_shape vs np.broadcast_shapes ==")
    cases = [((3, 1), (1, 4)), ((8, 1, 6, 1), (7, 1, 5)), ((5,), ()), ((0,), (1,)),
             ((2, 3), (3,)), ((2, 3), (2,))]
    for s1, s2 in cases:
        try:
            mine = broadcast_shape(s1, s2)
        except ValueError:
            mine = "ValueError"
        try:
            ref = np.broadcast_shapes(s1, s2)
        except ValueError:
            ref = "ValueError"
        print(f"{str(s1):>14} with {str(s2):<10} -> {str(mine):<14} numpy agrees: {mine == ref}")

    print("\n== the classic (3,) + (3, 1) surprise ==")
    v = np.array([1, 2, 3])
    print((v + v.reshape(3, 1)))

    print("\n== standardize_columns ==")
    X = np.array([[1.0, 10.0, 5.0], [2.0, 20.0, 5.0], [3.0, 30.0, 5.0]])
    Z = standardize_columns(X)
    print(Z)
    print("column means:", Z.mean(axis=0))
    print("column stds :", Z.std(axis=0))
    tricky = np.array([[0.1, 1.0], [0.1, 2.0], [0.1, 3.0]])
    print("std of a 0.1 column is not 0:", tricky.std(axis=0)[0] != 0)
    with np.errstate(all="ignore"):
        naive = (tricky - tricky.mean(0)) / np.where(tricky.std(0) == 0, 1, tricky.std(0))
    print("naive 'std == 0' guard, column 0:", naive[:, 0])
    print("ptp guard, column 0             :", standardize_columns(tricky)[:, 0])

    print("\n== outer_op ==")
    a, b = np.array([1, 2, 3]), np.array([10, 20])
    for op in (np.add, np.multiply, np.maximum):
        t = outer_op(a, b, op)
        print(op.__name__, t.tolist(), "loop and tile agree:",
              np.array_equal(t, outer_op_loop(a, b, op)) and np.array_equal(t, outer_op_tile(a, b, op)))
    print("times table 1..5:\n", outer_op(np.arange(1, 6), np.arange(1, 6), np.multiply), sep="")


if __name__ == "__main__":
    main()
