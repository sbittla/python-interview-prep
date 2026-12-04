"""
Exercise 12 — Learning-Rate Schedules and Gradient Clipping          [Tier: ◆ Extended]
Chapter 36 · Pattern: control the step size · Target time: 25 min

Problem
-------
1. Schedules, each a pure function of the 0-based step:
   - ``step_decay(step, base_lr, drop, every)`` = base_lr · drop^(step // every);
   - ``warmup_cosine(step, warmup, total, base_lr)``: linear warm-up from base_lr/warmup to
     base_lr over the first ``warmup`` steps, then cosine decay that reaches 0 at step total−1
     (same convention as §37.5's torch version).
2. Clipping, on a list of gradient arrays:
   - ``clip_by_value(grads, c)`` clamps every element to [−c, c];
   - ``clip_by_global_norm(grads, max_norm)`` scales *all* arrays by min(1, max_norm / N), N the
     L2 norm of every element concatenated; returns (clipped, N).
3. ``sgd_with_schedule(X, y, lr_fn, steps, batch, seed)``: mini-batch SGD on linear regression
   with lr_fn(step) as the learning rate; returns the parameter vector [w, b].
4. ``quartic_descent(w0, lr, steps, max_norm)``: gradient descent on f(w) = w⁴/4 (gradient w³),
   clipping the gradient norm to ``max_norm`` when it is not None; returns the final w.

Examples
--------
>>> [round(warmup_cosine(s, 2, 6, 1.0), 3) for s in range(6)]
[0.5, 1.0, 0.854, 0.5, 0.146, 0.0]

Constraints
-----------
- NumPy only. 1 ≤ warmup < total. max_norm > 0. All functions O(P) per call for P parameters.

Hints
-----
- Compute N with np.sqrt(sum((g**2).sum() for g in grads)); add no eps when N == 0 (min(1, ·)
  with N == 0 must not divide: return the gradients unchanged).
- Cosine phase: progress p = (step − warmup + 1) / (total − warmup), lr = base·½(1 + cos πp).

Wrong-but-tempting
------------------
- Clipping each parameter tensor separately by its own norm: the update direction changes.
- Clipping after optimizer.step() (too late) or before backward (no gradients yet).
- A schedule that reaches 0 before the last step: the remaining steps silently do nothing.

Follow-ups
----------
- Why linear warm-up for Adam/transformers? (Large early updates from noisy v̂ estimates.)
- Cyclical / one-cycle schedules; ReduceLROnPlateau.
- Log the pre-clip norm N: a sudden spike is the first sign of a bad batch or an lr too large.
"""
from __future__ import annotations

import math

import numpy as np


def step_decay(step: int, base_lr: float, drop: float = 0.5, every: int = 10) -> float:
    raise NotImplementedError("TODO")


def warmup_cosine(step: int, warmup: int, total: int, base_lr: float) -> float:
    raise NotImplementedError("TODO")


def clip_by_value(grads, c: float):
    raise NotImplementedError("TODO")


def clip_by_global_norm(grads, max_norm: float):
    raise NotImplementedError("TODO")


def sgd_with_schedule(X, y, lr_fn, steps: int = 600, batch: int = 8, seed: int = 0) -> np.ndarray:
    raise NotImplementedError("TODO")


def quartic_descent(w0: float, lr: float, steps: int, max_norm: float | None = None) -> float:
    raise NotImplementedError("TODO")


def main() -> None:
    print("warmup_cosine(2, 6):", [round(warmup_cosine(s, 2, 6, 1.0), 3) for s in range(6)])
    print("step_decay every 10:", [step_decay(s, 0.1, 0.5, 10) for s in (0, 9, 10, 25, 30)])

    grads = [np.array([3.0, 0.1]), np.array([[4.0]])]
    by_norm, n = clip_by_global_norm(grads, 1.0)
    by_val = clip_by_value(grads, 1.0)
    flat = lambda gs: np.concatenate([g.ravel() for g in gs])
    cos = lambda a, b: float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
    print(f"pre-clip global norm = {n:.4f}")
    print("clip by norm :", [np.round(g, 4).tolist() for g in by_norm],
          f"norm={np.linalg.norm(flat(by_norm)):.4f} cos to original={cos(flat(by_norm), flat(grads)):.4f}")
    print("clip by value:", [np.round(g, 4).tolist() for g in by_val],
          f"norm={np.linalg.norm(flat(by_val)):.4f} cos to original={cos(flat(by_val), flat(grads)):.4f}")
    small = [np.array([0.3, 0.4])]
    print("norm already below max is untouched:", bool(np.array_equal(clip_by_global_norm(small, 1.0)[0][0], small[0])))

    print("f(w)=w^4/4 from w0=5, lr=0.1, 200 steps:")
    print("  no clipping      -> w =", quartic_descent(5.0, 0.1, 200))
    print(f"  clip norm to 1.0 -> w = {quartic_descent(5.0, 0.1, 200, max_norm=1.0):.4f}")

    rng = np.random.default_rng(0)
    X = rng.normal(size=(500, 3))
    y = X @ np.array([2.0, -3.0, 0.5]) + 4.0 + 0.5 * rng.normal(size=500)
    closed = np.linalg.lstsq(np.hstack([X, np.ones((500, 1))]), y, rcond=None)[0]
    schedules = {
        "constant 0.1": lambda t: 0.1,
        "constant 0.01": lambda t: 0.01,
        "step decay 0.1, x0.5 every 100": lambda t: step_decay(t, 0.1, 0.5, 100),
        "warmup 20 + cosine from 0.1": lambda t: warmup_cosine(t, 20, 600, 0.1),
    }
    print("mini-batch SGD (batch 8, 600 steps), mean over 20 seeds of max |theta - closed form|:")
    for name, fn in schedules.items():
        gaps = [np.max(np.abs(sgd_with_schedule(X, y, fn, seed=s) - closed)) for s in range(20)]
        print(f"  {name:32s} {np.mean(gaps):.4f}")


if __name__ == "__main__":
    main()
