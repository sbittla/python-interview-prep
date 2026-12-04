"""
Exercise 09 — Embedding Layer: Lookup, Backward, Padding, Pooling  [Tier: ★ Core]
Chapter 38 · Pattern: gather forward / scatter-add backward · Target time: 30 min

Problem
-------
Implement an embedding layer in NumPy, the first layer of every language model:

- ``Embedding(num_embeddings, dim, padding_idx=None, seed=0)``: weight ``W`` of shape
  (V, D) drawn from N(0, 1) with ``np.random.default_rng(seed)``; if ``padding_idx`` is
  set, that row starts at zero.
- ``forward(ids)``: integer array of any shape -> ``ids.shape + (D,)``, i.e. ``W[ids]``.
  Reject non-integer ids and ids outside ``[0, V)`` with ``ValueError`` (NumPy would
  silently accept ``-1`` as "last row").
- ``backward(ids, grad_out)``: the gradient of the loss with respect to ``W``, shape (V, D).
  Row v receives the *sum* of ``grad_out`` over every position where ``ids == v``; the
  padding row gets zero gradient.
- ``sgd_step(grad, lr)``.
- ``mean_pool(H, mask)``: average the token vectors of each sequence over positions where
  ``mask`` is True; a sequence with no real tokens pools to zeros.

Examples
--------
>>> emb = Embedding(5, 3, padding_idx=0, seed=0)
>>> emb.forward(np.array([[1, 0, 1]])).shape
(1, 3, 3)
>>> g = emb.backward(np.array([1, 1]), np.ones((2, 3)))
>>> g[1].tolist(), g[0].tolist()
([2.0, 2.0, 2.0], [0.0, 0.0, 0.0])

Constraints
-----------
- Forward and backward work for ids of any shape (B, T), (T,), scalar.
- Deterministic for a given seed.

Edge cases
----------
- Repeated ids in one batch (the whole point of scatter-*add*).
- ``padding_idx`` given: zero at init, zero gradient, so it stays zero under SGD.
- Negative or too-large id; float ids such as ``1.0``.
- Empty batch: forward gives shape (0, D); backward gives all zeros.

Hints
-----
- ``np.add.at(dW, ids.ravel(), grad_out.reshape(-1, D))`` accumulates repeated indices.
- ``dW[ids] += grad`` does **not**: buffered fancy assignment writes each index once.

Approach ladder
---------------
1. Brute force — ``onehot_forward``: one-hot matmul ``onehot(ids) @ W``, O(n·V·D) time and an (n, V) matrix.
   Mathematically what an embedding is; the backward is ``onehot.T @ grad_out``.
2. Optimal    — ``forward``: gather ``W[ids]``: O(n·D), no (n, V) matrix. Backward is a scatter-add,
   O(n·D), touching only looked-up rows: why we move up, since V is often tens of
   thousands and n·V would dwarf everything else.

Wrong but tempting
------------------
- ``dW[ids] += grad_out``: with a repeated id, only one occurrence's gradient survives.
- Averaging, not summing, the gradient of a repeated id.
- Letting ``-1`` through: Python indexing makes it the last row, a silent wrong token.
- Mean-pooling over padding positions too (short sequences get pulled toward the pad vector).

Follow-ups
----------
- Tied embeddings: the output head reuses ``W`` (logits = h @ W.T), saving V·D parameters
  (→ §39.6).
- Why does plain SGD change only looked-up rows, while optimisers with momentum or decoupled
  weight decay can still move rows that got zero gradient this step?
- Memory: V·D parameters; a hypothetical V = 50,000, D = 768 table is 38.4 M floats,
  153.6 MB in float32.
"""
from __future__ import annotations

import numpy as np


class Embedding:
    def __init__(self, num_embeddings: int, dim: int, padding_idx: int | None = None, seed: int = 0):
        if padding_idx is not None and not 0 <= padding_idx < num_embeddings:
            raise ValueError("padding_idx out of range")
        rng = np.random.default_rng(seed)
        self.W = rng.standard_normal((num_embeddings, dim))
        self.padding_idx = padding_idx
        if padding_idx is not None:
            self.W[padding_idx] = 0.0

    def _check(self, ids) -> np.ndarray:
        ids = np.asarray(ids)
        if ids.size and not np.issubdtype(ids.dtype, np.integer):
            raise ValueError(f"ids must be integers, got {ids.dtype}")
        ids = ids.astype(np.int64)
        if ids.size and (ids.min() < 0 or ids.max() >= len(self.W)):
            raise ValueError(f"id out of range [0, {len(self.W)})")
        return ids

    def forward(self, ids) -> np.ndarray:
        return self.W[self._check(ids)]                      # gather: ids.shape + (D,)

    def backward(self, ids, grad_out: np.ndarray) -> np.ndarray:
        ids = self._check(ids)
        D = self.W.shape[1]
        dW = np.zeros_like(self.W)
        np.add.at(dW, ids.ravel(), np.asarray(grad_out).reshape(-1, D))   # scatter-ADD
        if self.padding_idx is not None:
            dW[self.padding_idx] = 0.0
        return dW

    def sgd_step(self, grad: np.ndarray, lr: float) -> None:
        self.W -= lr * grad


def onehot_forward(ids, W: np.ndarray) -> np.ndarray:
    """Rung 1: one-hot rows times the table. O(n·V·D)."""
    ids = np.asarray(ids)
    onehot = (ids.reshape(-1, 1) == np.arange(len(W))).astype(W.dtype)   # (n, V)
    return (onehot @ W).reshape(ids.shape + (W.shape[1],))


def onehot_backward(ids, grad_out: np.ndarray, V: int) -> np.ndarray:
    ids = np.asarray(ids)
    onehot = (ids.reshape(-1, 1) == np.arange(V)).astype(float)
    return onehot.T @ np.asarray(grad_out).reshape(len(onehot), -1)


def backward_wrong(ids, grad_out: np.ndarray, V: int) -> np.ndarray:
    """WRONG: buffered fancy-index += keeps one write per repeated id."""
    ids = np.asarray(ids).ravel()
    g = np.asarray(grad_out).reshape(len(ids), -1)
    dW = np.zeros((V, g.shape[1]))
    dW[ids] += g
    return dW


def mean_pool(H: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """H: (B, T, D), mask: (B, T) bool -> (B, D); all-False rows -> zeros."""
    m = np.asarray(mask, dtype=H.dtype)[..., None]
    total = (H * m).sum(axis=1)
    count = m.sum(axis=1)
    return np.divide(total, count, out=np.zeros_like(total), where=count > 0)


def main() -> None:
    emb = Embedding(6, 4, padding_idx=0, seed=38)
    ids = np.array([[3, 1, 3, 0], [5, 0, 0, 0]])        # 0 = <pad>
    H = emb.forward(ids)
    print(f"ids shape {ids.shape} -> forward shape {H.shape}")
    print(f"gather == one-hot matmul: {np.allclose(H, onehot_forward(ids, emb.W))}")
    print(f"pad row is zero: {bool(np.all(emb.W[0] == 0))}")

    rng = np.random.default_rng(0)
    G = rng.standard_normal(H.shape)                     # upstream gradient dL/dH
    dW = emb.backward(ids, G)
    ref = onehot_backward(ids, G, 6)
    ref[0] = 0.0
    print(f"\nscatter-add == one-hot backward: {np.allclose(dW, ref)}")
    wrong = backward_wrong(ids, G, 6)
    print(f"row 3 (id used twice) correct: {np.round(dW[3], 3).tolist()}")
    print(f"row 3 with dW[ids] += g:       {np.round(wrong[3], 3).tolist()}")

    eps, (r, c) = 1e-6, (3, 2)                           # finite-difference check, L = sum(H * G)
    Wp = emb.W.copy(); Wp[r, c] += eps
    Wm = emb.W.copy(); Wm[r, c] -= eps
    numeric = ((Wp[ids] * G).sum() - (Wm[ids] * G).sum()) / (2 * eps)
    print(f"finite difference dL/dW[3,2]: {numeric:.6f}  analytic: {dW[r, c]:.6f}")

    before = emb.W.copy()
    emb.sgd_step(dW, lr=0.1)
    changed = np.flatnonzero(np.any(emb.W != before, axis=1)).tolist()
    print(f"\nrows changed by one SGD step: {changed}  (looked up: {sorted(set(ids.ravel().tolist()) - {0})})")
    print(f"pad row still zero: {bool(np.all(emb.W[0] == 0))}")

    mask = ids != 0
    pooled = mean_pool(emb.forward(ids), mask)
    naive = emb.forward(ids).mean(axis=1)
    print(f"\nmasked mean == mean of real tokens: {np.allclose(pooled[1], emb.W[5])}")
    print(f"unmasked mean of row 1 is 1/4 of it: {np.allclose(naive[1], emb.W[5] / 4)}")
    print(f"all-pad sequence pools to zeros: {mean_pool(emb.forward(np.zeros((1, 3), int)), np.zeros((1, 3), bool)).tolist()}")

    for bad in ([-1], [6], [1.0]):
        try:
            emb.forward(np.array(bad))
        except ValueError as e:
            print(f"forward({bad}) -> ValueError: {e}")
    print(f"empty batch: {emb.forward(np.zeros((0,), int)).shape}  numpy W[-1] silently works: {emb.W[-1].shape}")
    V, D = 50_000, 768
    print(f"table V={V}, D={D}: {V * D / 1e6:.1f} M params, {V * D * 4 / 1e6:.1f} MB float32")


if __name__ == "__main__":
    main()
