"""
Exercise 10 — Optimisers from Scratch: SGD, Momentum, RMSprop, Adam   [Tier: ★ Core]
Chapter 36 · Pattern: stateful update rules · Target time: 30 min

Problem
-------
Implement four optimisers with a common interface ``opt.step(w, g) -> new_w`` (w and g are
NumPy arrays of the same shape; the optimiser keeps its own state between calls):

- ``SGD(lr)``:                     w ← w − lr·g
- ``Momentum(lr, beta)``:          v ← beta·v + g;               w ← w − lr·v   (PyTorch form)
- ``RMSprop(lr, rho, eps)``:       s ← rho·s + (1−rho)·g²;       w ← w − lr·g / (√s + eps)
- ``Adam(lr, b1, b2, eps, weight_decay, decoupled, bias_correction)``:
      m ← b1·m + (1−b1)·g;  v ← b2·v + (1−b2)·g²;  m̂ = m/(1−b1ᵗ), v̂ = v/(1−b2ᵗ)
      w ← w − lr·m̂ / (√v̂ + eps)
  ``weight_decay`` λ with ``decoupled=False`` adds λ·w to g (Adam + L2); with ``decoupled=True``
  it shrinks w ← w − lr·λ·w separately (AdamW).

Then ``minimise(opt, grad_fn, w0, steps)`` returns the trajectory, and
``minibatch_linear_regression(opt, X, y, batch, epochs, seed)`` trains y ≈ Xw + b with shuffled
mini-batches and returns (w, b).

Examples
--------
>>> Adam(lr=0.1).step(np.array([1.0]), np.array([50.0])).round(6).tolist()
[0.9]

Constraints
-----------
- NumPy only; every optimiser costs O(P) time per step for P parameters.

Approach ladder
---------------
1. SGD — no state. Why move up: on an ill-conditioned loss the step size is capped by the
   steepest direction (lr < 2/λ_max) so flat directions crawl.
2. Momentum — +P memory. Accumulates a velocity: consistent gradient directions speed up,
   oscillating ones cancel. Why move up: one lr still serves every coordinate.
3. RMSprop — +P memory. Divides by a running RMS of each coordinate's gradient, so each
   coordinate gets its own effective step (and multiplying the loss by a constant barely
   changes the steps). Why move up: no momentum, and s starts at 0 so early steps are too big.
4. Adam — +2P memory. Momentum on m plus RMSprop on v, with bias correction for the zero
   initialisation. The default for deep nets; AdamW for weight decay.

Hints
-----
- Keep a step counter t (starting at 1) for Adam's bias correction.
- With bias correction, Adam's very first step is lr·g/(|g| + eps) ≈ lr·sign(g) per coordinate.

Wrong-but-tempting
------------------
- Skipping bias correction: the first Adam step becomes (1−b1)/√(1−b2) ≈ 3.16× too large
  with the default betas (main shows it).
- Adding L2 to the gradient and calling it AdamW: the penalty then gets divided by √v̂, so heavily
  updated weights are barely decayed. With plain SGD the two are identical.
- Initialising v (or s) at 1 "to avoid dividing by zero": eps already does that.

Follow-ups
----------
- Nesterov momentum: evaluate the gradient at the look-ahead point w − lr·beta·v.
- Why does Adam sometimes generalise worse than SGD + momentum on vision models?
- Learning-rate schedules and gradient clipping: Exercise 12.
"""
from __future__ import annotations

import numpy as np


class SGD:
    def __init__(self, lr: float):
        self.lr = lr

    def step(self, w: np.ndarray, g: np.ndarray) -> np.ndarray:
        return w - self.lr * g


class Momentum:
    def __init__(self, lr: float, beta: float = 0.9):
        self.lr, self.beta, self.v = lr, beta, None

    def step(self, w, g):
        self.v = g.copy() if self.v is None else self.beta * self.v + g
        return w - self.lr * self.v


class RMSprop:
    def __init__(self, lr: float, rho: float = 0.99, eps: float = 1e-8):
        self.lr, self.rho, self.eps, self.s = lr, rho, eps, None

    def step(self, w, g):
        if self.s is None:
            self.s = np.zeros_like(w)
        self.s = self.rho * self.s + (1 - self.rho) * g * g
        return w - self.lr * g / (np.sqrt(self.s) + self.eps)


class Adam:
    def __init__(self, lr: float = 1e-3, b1: float = 0.9, b2: float = 0.999, eps: float = 1e-8,
                 weight_decay: float = 0.0, decoupled: bool = True, bias_correction: bool = True):
        self.lr, self.b1, self.b2, self.eps = lr, b1, b2, eps
        self.wd, self.decoupled, self.bias_correction = weight_decay, decoupled, bias_correction
        self.m = self.v = None
        self.t = 0

    def step(self, w, g):
        if self.m is None:
            self.m, self.v = np.zeros_like(w), np.zeros_like(w)
        if self.wd and not self.decoupled:
            g = g + self.wd * w                       # Adam + L2: penalty goes through 1/sqrt(v)
        self.t += 1
        self.m = self.b1 * self.m + (1 - self.b1) * g
        self.v = self.b2 * self.v + (1 - self.b2) * g * g
        m_hat, v_hat = self.m, self.v
        if self.bias_correction:
            m_hat = self.m / (1 - self.b1 ** self.t)
            v_hat = self.v / (1 - self.b2 ** self.t)
        if self.wd and self.decoupled:
            w = w - self.lr * self.wd * w             # AdamW: decay applied outside the ratio
        return w - self.lr * m_hat / (np.sqrt(v_hat) + self.eps)


def minimise(opt, grad_fn, w0, steps: int) -> list[np.ndarray]:
    w = np.array(w0, dtype=float)
    path = [w]
    for _ in range(steps):
        w = opt.step(w, grad_fn(w))
        path.append(w)
    return path


# Ill-conditioned quadratic f(w) = ½(w₀² + 50·w₁²): curvatures 1 and 50.
H = np.array([1.0, 50.0])


def quad(w: np.ndarray) -> float:
    return float(0.5 * (H * w * w).sum())


def quad_grad(w: np.ndarray) -> np.ndarray:
    return H * w


def steps_to(path, tol: float = 1e-6):
    """First step after which f stays below tol for the rest of the path (None if never)."""
    above = [t for t, w in enumerate(path) if not quad(w) < tol]
    if not above:
        return 0
    return None if above[-1] == len(path) - 1 else above[-1] + 1


def minibatch_linear_regression(opt, X, y, batch: int = 16, epochs: int = 50, seed: int = 0):
    rng = np.random.default_rng(seed)
    n, d = X.shape
    theta = np.zeros(d + 1)                            # [w, b] optimised as one vector
    Xb = np.hstack([X, np.ones((n, 1))])
    for _ in range(epochs):
        order = rng.permutation(n)
        for s in range(0, n, batch):
            idx = order[s:s + batch]
            err = Xb[idx] @ theta - y[idx]
            theta = opt.step(theta, 2.0 * Xb[idx].T @ err / len(idx))
    return theta[:-1], theta[-1]


def main() -> None:
    w0 = np.array([10.0, 1.0])
    print("f(w) = 0.5*(w0^2 + 50*w1^2), start", w0.tolist(), "- steps until f stays < 1e-6 (of 500):")
    kappa = H.max() / H.min()
    hb_lr = 4 / (np.sqrt(H.max()) + np.sqrt(H.min())) ** 2           # heavy-ball optimal settings
    hb_beta = ((np.sqrt(kappa) - 1) / (np.sqrt(kappa) + 1)) ** 2
    configs = [("SGD lr=0.039", SGD(0.039)), ("SGD lr=0.041 (> 2/50)", SGD(0.041)),
               ("Momentum lr=0.039 beta=0.9", Momentum(0.039, 0.9)),
               (f"Momentum lr={hb_lr:.4f} beta={hb_beta:.3f}", Momentum(hb_lr, hb_beta)),
               ("RMSprop lr=0.06", RMSprop(0.06)), ("RMSprop lr=1.0", RMSprop(1.0)),
               ("Adam lr=0.3", Adam(0.3))]
    for name, opt in configs:
        path = minimise(opt, quad_grad, w0, 500)
        print(f"  {name:30s} steps={steps_to(path)}  final f={quad(path[-1]):.3g}")

    g = np.array([50.0, -0.001])
    with_bc = Adam(lr=0.1).step(np.zeros(2), g)
    without = Adam(lr=0.1, bias_correction=False).step(np.zeros(2), g)
    print("Adam first step with bias correction   :", np.round(with_bc, 4).tolist())
    print("Adam first step without bias correction:", np.round(without, 4).tolist())
    scaled = Adam(lr=0.1).step(np.zeros(2), 1000 * g)
    print("Adam first step, gradient x1000        :", np.round(scaled, 4).tolist())

    # Adam + L2 vs AdamW. Weight 0 gets large gradients that average to zero (+100, -100, ...);
    # weight 1 gets no loss gradient at all. Only weight decay should move either on average.
    l2 = Adam(lr=0.01, weight_decay=0.1, decoupled=False)
    adamw = Adam(lr=0.01, weight_decay=0.1, decoupled=True)
    wl, ww = np.ones(2), np.ones(2)
    for t in range(200):
        grads = np.array([100.0 * (-1) ** t, 0.0])
        wl, ww = l2.step(wl, grads), adamw.step(ww, grads)
    print("after 200 steps, Adam+L2:", np.round(wl, 4).tolist(), " AdamW:", np.round(ww, 4).tolist(),
          f" (1-lr*wd)^200 = {(1 - 0.01 * 0.1) ** 200:.4f}")
    s1, s2 = SGD(0.1), SGD(0.1)
    a = s1.step(np.array([2.0]), np.array([3.0]) + 0.5 * np.array([2.0]))   # L2 in the gradient
    b = s2.step(np.array([2.0]) * (1 - 0.1 * 0.5), np.array([3.0]))          # decoupled decay
    print("SGD: L2-in-gradient == decoupled decay:", bool(np.allclose(a, b)))

    # Mini-batch training of linear regression vs the closed form.
    rng = np.random.default_rng(0)
    X = rng.normal(size=(400, 3))
    y = X @ np.array([2.0, -3.0, 0.5]) + 4.0 + 0.5 * rng.normal(size=400)
    Xb = np.hstack([X, np.ones((400, 1))])
    closed = np.linalg.lstsq(Xb, y, rcond=None)[0]
    print("closed form [w, b]:", np.round(closed, 4).tolist())
    for name, opt in [("SGD lr=0.01", SGD(0.01)), ("Momentum lr=0.01", Momentum(0.01)),
                      ("Adam lr=0.01", Adam(0.01))]:
        w_, b_ = minibatch_linear_regression(opt, X, y, batch=16, epochs=50, seed=0)
        gap = np.max(np.abs(np.r_[w_, b_] - closed))
        print(f"  {name:17s} max |theta - closed form| = {gap:.4f}")


if __name__ == "__main__":
    main()
