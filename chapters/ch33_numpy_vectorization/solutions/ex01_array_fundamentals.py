"""
Exercise 01 — Array Fundamentals: dtypes, shapes, creation      [Tier: ★ Core]
Chapter 33 · Pattern: array creation / dtype awareness · Target time: 10 min

Problem
-------
Write three small utilities that an interviewer uses to check you understand what an ndarray is:

1. ``array_info(a)`` returns a dict with ``shape``, ``ndim``, ``size``, ``dtype`` (as a string)
   and ``nbytes`` of the array.
2. ``safe_sum(a)`` returns the exact sum of an integer array as a Python ``int``, for any integer
   dtype, including ``int64`` values large enough that an ``int64`` accumulator would wrap.
3. ``make_grid(h, w)`` returns an ``(h, w)`` int64 array whose entry ``[i, j] == i * w + j``
   (row-major cell number), built without a Python loop.

Examples
--------
>>> array_info(np.zeros((2, 3), dtype=np.float32))["nbytes"]
24
>>> safe_sum(np.array([100, 100], dtype=np.int8))
200
>>> safe_sum(np.array([2**62, 2**62], dtype=np.int64))   # a.sum() wraps to a negative number
9223372036854775808
>>> make_grid(2, 3).tolist()
[[0, 1, 2], [3, 4, 5]]

Constraints
-----------
- 0 <= h, w <= 10_000; empty arrays allowed.

Hints
-----
- ``a.itemsize * a.size == a.nbytes``.
- ``a.sum()`` already widens int8/int16/int32 to the default int (int64 on NumPy 2, on every OS;
  NumPy 1.x on Windows used int32). Elementwise ``a + a`` does NOT widen: int8 100 + 100 = -56.
- An ``int64`` sum wraps silently. Bound it first: if ``max|a| * a.size < 2**63`` it cannot wrap.
- ``np.arange(h * w).reshape(h, w)``.

Approach ladder (make_grid)
---------------------------
1. Brute force — nested Python loops writing ``out[i, j]``: O(hw) time, O(hw) memory, but every
   step is an interpreted Python operation plus a boxed int.
2. Improved   — broadcasting ``np.arange(h)[:, None] * w + np.arange(w)``: O(hw) in C, O(h + w)
   extra memory for the two index vectors. Why move up from 1: no per-element Python work.
3. Optimal    — ``np.arange(h*w).reshape(h, w)``: one C-level fill, O(hw) memory; the reshape is a
   view (no copy). Why move up from 2: one pass, no temporaries, and it states the intent.

Approach ladder (safe_sum)
--------------------------
1. Brute force — ``sum(int(v) for v in a)``: always exact (Python ints are unbounded), O(n) Python steps.
2. Improved   — ``a.sum(dtype=np.int64)``: O(n) in C, but wraps silently past 2**63 - 1.
3. Optimal    — O(n) bound check (``max|a| * n``) then the C sum when it cannot wrap, falling back to
   exact object-dtype summation only when it could. Why move up: C speed with a correctness proof.

Follow-ups
----------
- Why does ``np.array([1, 2.5])`` become float64? (upcasting to a common dtype)
- What is the difference between ``np.empty`` and ``np.zeros``? (uninitialised memory)
- How much memory does a (1000, 1000) float32 array take? (4 MB)
"""
from __future__ import annotations

import numpy as np


def array_info(a: np.ndarray) -> dict:
    return {
        "shape": tuple(a.shape),
        "ndim": a.ndim,
        "size": a.size,
        "dtype": str(a.dtype),
        "nbytes": a.nbytes,
    }


def safe_sum_loop(a: np.ndarray) -> int:
    return sum(int(v) for v in np.asarray(a).ravel())


def safe_sum(a: np.ndarray) -> int:
    a = np.asarray(a)
    if not (np.issubdtype(a.dtype, np.integer) or a.dtype == np.bool_):
        raise TypeError(f"integer array expected, got {a.dtype}")
    if a.size == 0:
        return 0
    if a.dtype == np.bool_:
        return int(np.count_nonzero(a))
    # Python ints here, so the bound itself cannot overflow.
    biggest = max(abs(int(a.min())), abs(int(a.max())))
    if np.issubdtype(a.dtype, np.unsignedinteger):
        if biggest * a.size < 2**64:
            return int(a.sum(dtype=np.uint64))
    elif biggest * a.size < 2**63:
        return int(a.sum(dtype=np.int64))
    return int(a.astype(object).sum())          # exact but slow: Python ints


def make_grid_loop(h: int, w: int) -> np.ndarray:
    out = np.empty((h, w), dtype=np.int64)
    for i in range(h):
        for j in range(w):
            out[i, j] = i * w + j
    return out


def make_grid_broadcast(h: int, w: int) -> np.ndarray:
    return np.arange(h, dtype=np.int64)[:, None] * w + np.arange(w, dtype=np.int64)


def make_grid(h: int, w: int) -> np.ndarray:
    return np.arange(h * w, dtype=np.int64).reshape(h, w)


def main() -> None:
    np.set_printoptions(precision=4, suppress=True)
    print("== creation functions ==")
    print("zeros   :", np.zeros(3))
    print("ones int:", np.ones(3, dtype=np.int32))
    print("arange  :", np.arange(0, 10, 3))
    print("linspace:", np.linspace(0, 1, 5))
    print("full    :", np.full((2, 2), 7))
    print("eye     :\n", np.eye(3, dtype=int), sep="")

    print("\n== dtype upcasting ==")
    print("[1, 2.5]      ->", np.array([1, 2.5]).dtype)
    print("[1, True]     ->", np.array([1, True]).dtype)
    print("uint8 + int8  ->", (np.ones(1, np.uint8) + np.ones(1, np.int8)).dtype)
    print("int64 + uint64->", (np.ones(1, np.int64) + np.ones(1, np.uint64)).dtype)
    print("f32 + 3.0     ->", (np.ones(1, np.float32) + 3.0).dtype, "(NumPy 2: Python scalars are weak)")
    print("['a', 1]      ->", np.array(["a", 1]).dtype)
    print("int32 + f32   ->", (np.ones(1, np.int32) + np.ones(1, np.float32)).dtype)

    print("\n== array_info ==")
    for a in [np.zeros((2, 3), dtype=np.float32), np.arange(5), np.empty((0, 4))]:
        print(array_info(a))

    print("\n== overflow and safe_sum ==")
    small = np.array([100, 100, 100], dtype=np.int8)
    print("int8 elementwise 100+100 :", small[:2] + small[1:])  # wraps around
    print("safe_sum(int8)           :", safe_sum(small))
    u = np.full(1000, 255, dtype=np.uint8)
    print("safe_sum(uint8 x1000)    :", safe_sum(u))
    print("int8 .sum() dtype        :", small.sum().dtype, "(sum widens; elementwise + does not)")
    big = np.array([2**62, 2**62], dtype=np.int64)
    print("int64 .sum() wraps       :", big.sum())
    print("safe_sum(int64)          :", safe_sum(big), "== loop:", safe_sum(big) == safe_sum_loop(big))
    print("astype float -> int truncates:", np.array([1.9, -1.9]).astype(int))

    print("\n== make_grid ==")
    g = make_grid(3, 4)
    print(g)
    print("loop == vectorised:", np.array_equal(g, make_grid_loop(3, 4)))
    print("broadcast agrees  :", np.array_equal(g, make_grid_broadcast(3, 4)))
    print("empty grid shape  :", make_grid(0, 5).shape)


if __name__ == "__main__":
    main()
