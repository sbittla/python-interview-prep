# Chapter 33 — NumPy and Vectorisation

Manuscript: `manuscript/ch33_numpy_vectorization.md`. Packages: numpy, stdlib, pytest.
Verified with NumPy 2.5.5 on CPython 3.13; code is written for Python 3.10+ and NumPy 2.x
(NEP 50 promotion rules: `uint8_array + 10` stays `uint8`, `+ 300` raises `OverflowError`).
Every solution checks its vectorised answer against a Python-loop reference, and each docstring
gives the approach ladder with time, memory and "why move up" for every rung.

| ID | Title | Tier | Pattern | Sections |
|---|---|---|---|---|
| ex01 | Array fundamentals: dtypes, overflow-safe sum, grid | ★ Core | creation functions, dtype promotion, int64 wrap | 33.1 |
| ex02 | Boolean and fancy indexing, top-k | ★ Core | masks, views vs copies, `argpartition` + `lexsort` | 33.2 |
| ex03 | Broadcasting rules | ★ Core | right-align shapes, `[:, None]`, exact constant-column test | 33.3 |
| ex04 | Vectorising loops | ★ Core | `np.select`, `einsum`, `diff`, `maximum.accumulate` | 33.4 |
| ex05 | Aggregations along axes | ★ Core | `axis`/`keepdims`, NaN-aware stats, `bincount` group-by, `add.at` | 33.5 |
| ex06 | Pairwise Euclidean distance matrix | ★ Core | (m,1,d)-(1,n,d) broadcast vs Gram trick | 33.9 |
| ex07 | Cosine similarity and top-k retrieval | ★ Core | row-normalise + matmul, zero vectors | 33.9 |
| ex08 | One-hot encoding and back | ★ Core | fancy-index assignment, `np.unique(return_inverse=True)` | 33.2, 33.10 |
| ex09 | Numerically stable softmax | ★ Core | max-shift along an axis with `keepdims` | 33.4, 33.5 |
| ex10 | Moving average three ways | ★ Core | prefix sums, `convolve`, `sliding_window_view` | 33.4, 33.10 |
| ex11 | Image-like array operations | ◆ Extended | uint8 clipping, reshape pooling, HWC→CHW | 33.7, 33.10 |
| ex12 | Linear algebra: solve, inverse, least squares | ★ Core | `solve` vs `inv`, `lstsq`, `cond`, Gaussian elimination | 33.6 |
| ex13 | Reshape, transpose, stack: batching and patches | ◆ Extended | reshape → transpose → reshape (ViT patchify) | 33.7 |
| ex14 | Random numbers, seeding, reproducible splits | ★ Core | `default_rng`, vectorised bootstrap, `SeedSequence.spawn` | 33.8 |

## How to run

```bash
OPENBLAS_NUM_THREADS=4 .venv/Scripts/python chapters/ch33_numpy_vectorization/solutions/ex06_pairwise_distances.py
.venv/Scripts/python -m pytest chapters/ch33_numpy_vectorization                       # reference solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch33_numpy_vectorization      # your stubs
.venv/Scripts/python tools/run_all.py --chapter 33                                     # regenerate outputs/
```

`exercises/` holds each solution with the approach ladder removed and function bodies replaced by
`raise NotImplementedError("TODO")`; ex04 keeps its reference loops, which are part of the problem.
Four tests check NumPy behaviour directly (broadcasting of `(3,)` with `(3, 1)`, repeated-index
assignment, uint8 wrap-around, transpose-then-reshape copies), so they pass against the stubs too.
Speed demos print `True`/`False` comparisons, never timings. Printed arrays use
`np.set_printoptions(precision=4, suppress=True)`.
