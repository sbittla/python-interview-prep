"""
Exercise 13 — Reshape, Transpose, Stack: Batching and Patches    [Tier: ◆ Extended]
Chapter 33 · Pattern: reshape/transpose choreography · Target time: 20 min

Problem
-------
1. ``to_batches(X, batch_size, pad_value=0)``: (n, d) → (num_batches, batch_size, d), padding the
   last batch with ``pad_value``; also return a boolean mask (num_batches, batch_size) that is True
   for real rows.
2. ``patchify(img, p)``: (H, W, C) with H, W divisible by p → (num_patches, p*p*C) in row-major
   patch order (the first step of a Vision Transformer).
3. ``unpatchify(patches, H, W, C, p)``: exact inverse of ``patchify``.

Examples
--------
>>> to_batches(np.arange(10).reshape(5, 2), 2)[0].shape
(3, 2, 2)
>>> patchify(np.arange(16).reshape(4, 4, 1), 2)[0].tolist()
[0, 1, 4, 5]

Constraints
-----------
- Raise ``ValueError`` if H or W is not divisible by p, if batch_size < 1, or if the patches do
  not match (H, W, C, p) in ``unpatchify``.

Hints
-----
- ``np.concatenate`` along axis 0 with a padding block, then ``reshape``.
- Patchify: reshape (H/p, p, W/p, p, C) → transpose to (H/p, W/p, p, p, C) → reshape.
- ``transpose`` only changes strides; ``reshape`` returns a view when new strides can describe
  the result and copies otherwise (the final patchify reshape must copy).

Follow-ups
----------
- ``stack`` vs ``concatenate`` vs ``vstack``/``hstack``: which adds an axis?
- Why does ``x.T.reshape(-1)`` differ from ``x.reshape(-1)``? (memory order)
"""
from __future__ import annotations

import numpy as np


def to_batches(X: np.ndarray, batch_size: int, pad_value=0) -> tuple[np.ndarray, np.ndarray]:
    raise NotImplementedError("TODO")


def patchify_loop(img, p):
    raise NotImplementedError("TODO")


def patchify(img: np.ndarray, p: int) -> np.ndarray:
    raise NotImplementedError("TODO")


def patchify_rows(img, p):
    raise NotImplementedError("TODO")


def unpatchify(patches: np.ndarray, H: int, W: int, C: int, p: int) -> np.ndarray:
    raise NotImplementedError("TODO")


def main() -> None:
    np.set_printoptions(precision=4, suppress=True)
    a = np.arange(6)
    print("reshape(2, 3):\n", a.reshape(2, 3), sep="")
    print("reshape(3, -1):\n", a.reshape(3, -1), sep="")
    m = a.reshape(2, 3)
    print("m.T:\n", m.T, sep="")
    print("m.reshape(-1)  :", m.reshape(-1))
    print("m.T.reshape(-1):", m.T.reshape(-1))
    print("m.T is a view  :", np.shares_memory(m, m.T), " contiguous:", m.T.flags["C_CONTIGUOUS"])

    print("\n== stack vs concatenate ==")
    u, v = np.array([1, 2, 3]), np.array([4, 5, 6])
    print("stack axis0 :", np.stack([u, v]).shape, " stack axis1:", np.stack([u, v], axis=1).shape)
    print("concatenate :", np.concatenate([u, v]).shape)
    print("vstack/hstack:", np.vstack([u, v]).shape, np.hstack([u, v]).shape)
    print("u[:, None] / u[None, :]:", u[:, None].shape, u[None, :].shape)
    print("squeeze/expand_dims    :", np.zeros((1, 3, 1)).squeeze().shape, np.expand_dims(u, 0).shape)

    print("\n== to_batches ==")
    X = np.arange(10).reshape(5, 2)
    B, mask = to_batches(X, 2, pad_value=-1)
    print("batches shape:", B.shape)
    print(B)
    print("mask:\n", mask, sep="")
    print("real rows recovered:", np.array_equal(B[mask], X))

    print("\n== patchify ==")
    img = np.arange(4 * 4 * 1).reshape(4, 4, 1)
    P = patchify(img, 2)
    print(P)
    rng = np.random.default_rng(13)
    big = rng.integers(0, 255, size=(32, 48, 3))
    Pb = patchify(big, 8)
    print("(32,48,3) p=8 ->", Pb.shape)
    print("loop agrees     :", np.array_equal(Pb, patchify_loop(big, 8)),
          " row loop agrees:", np.array_equal(Pb, patchify_rows(big, 8)))
    print("patchify output is a copy:", not np.shares_memory(Pb, big))
    print("round trip exact:", np.array_equal(unpatchify(Pb, 32, 48, 3, 8), big))
    try:
        patchify(big, 5)
    except ValueError as e:
        print("p=5 -> ValueError:", e)


if __name__ == "__main__":
    main()
