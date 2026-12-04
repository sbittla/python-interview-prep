# Chapter 33. NumPy and Vectorisation

★ Core · Tracks M L · Study time ≈ 5 h · Prerequisites: Chapter 8 (Big-O), §10.8 (prefix sums), §7.8 (floats)

**Learning objectives**

- Predict shapes and dtypes: broadcasting, axis reductions, NumPy 2 promotion.
- Replace loops with ufuncs, masks, `accumulate` and matmul, checked against a loop with `np.allclose`.
- Write overflow- and NaN-safe distances, cosine and softmax; give each rung's time and memory.

> **Recognise it.** "Without a loop"; "every pair"; "per row / column"; "normalise"; "batch".
> Name the shapes first: inputs, result, largest temporary.

**Version baseline.** NumPy 2.5.5, CPython 3.13. NumPy 2 (NEP 50): Python scalars are *weak*, so
`int8_array + 1` stays `int8`. The default int is `int64` on every 64-bit platform (NumPy 1.x on Windows: `int32`).

## 33.1 Arrays, dtypes, shapes, creation functions

An `ndarray` is one typed buffer plus shape and strides. Create with `zeros`, `ones`, `full`,
`arange` (end excluded), `linspace` (end included), `eye`, `empty` (uninitialised). Mixed inputs
promote to one dtype; elementwise integer overflow wraps silently.

```python
import numpy as np

a = np.zeros((2, 3), dtype=np.float32)
print(a.shape, a.ndim, a.size, a.dtype, a.nbytes, np.array([1, 2.5]).dtype)
small = np.array([100, 100], dtype=np.int8)
print(small + small, small.sum(), small.sum().dtype)     # elementwise wraps; sum widens
print((small + 1).dtype, (np.ones(2, np.float32) + 3.0).dtype)   # Python scalars are weak
try:
    small + 300                                           # Python int does not fit int8
except OverflowError as e:
    print("OverflowError:", e)
print(np.array([2**62, 2**62]).sum())                     # int64 wraps silently
```

```text
(2, 3) 2 6 float32 24 float64
[-56 -56] 200 int64
int8 float32
OverflowError: Python integer 300 out of bounds for int8
-9223372036854775808
```

Array pairs: `uint8 + int8` → `int16`; `int64 + uint64` → `float64`. ex01's `safe_sum` checks
`max|a|·n` before trusting an `int64` sum.
→ repo: `chapters/ch33_numpy_vectorization/solutions/ex01_array_fundamentals.py`

## 33.2 Indexing, slicing, boolean and fancy indexing

| Index | Returns |
|---|---|
| Basic slice, or integers on only some axes: `a[0, :2]`, `a[::2]` | **view** (shares memory) |
| Boolean mask: `a[a % 2 == 1]` | copy, 1-D |
| Integer arrays (fancy): `a[[0, 2], [1, 3]]` | copy, indices paired elementwise |
| Any of these *left* of `=`: `a[a > 10] = 0` | writes in place |

```python
import numpy as np

a = np.arange(12).reshape(3, 4)
v = a[0, :2]                     # basic slice: a view
v[0] = 99
odd = a[a % 2 == 1]              # boolean mask: a copy
print(a[0, 0], np.shares_memory(a, v), np.shares_memory(a, odd))
a[a > 10] = 0                    # mask on the LEFT of = writes in place
print(a[[0, 2], [1, 3]], np.where(a > 5, a, -1)[1])
```

```text
99 True False
[1 0] [-1 -1  6  7]
```

Combine masks with `&`, `|`, `~`, parenthesising each comparison. Top-k (ex02): stable
`argsort`, O(n log n), then `argpartition` + `lexsort` of k candidates, O(n + k log k) (→ §15.5).
→ repo: `chapters/ch33_numpy_vectorization/solutions/ex02_indexing_masks.py`

## 33.3 Broadcasting rules

Right-align the shapes, pad the shorter with leading 1s; each pair of sizes must be equal or
contain a 1, and the result takes the larger. Size-1 axes stretch with stride 0: no copy.

```text
A       (8, 1, 6, 1)
B          (7, 1, 5)
result  (8, 7, 6, 5)      (2, 3) with (2,)  ->  error: 3 vs 2
```

```python
import numpy as np

v = np.array([1, 2, 3])
X = np.arange(6.0).reshape(3, 2)
print((v + v[:, None]).shape)                # (3,) + (3, 1) -> (3, 3), not (3,)
print((X - X.mean(axis=0)).sum(axis=0))      # (3, 2) - (2,): columns centred
try:
    X - X.mean(axis=1)                       # (3, 2) - (3,): trailing 2 vs 3
except ValueError as e:
    print("ValueError:", str(e).strip())
print((X - X.mean(axis=1, keepdims=True))[0], np.broadcast_to(v, (2, 3)).strides)
```

```text
(3, 3)
[0. 0.]
ValueError: operands could not be broadcast together with shapes (3,2) (3,)
[-0.5  0.5] (0, 8)
```

**Pitfalls.** (n, 1) predictions minus (n,) labels silently give (n, n). A column of three 0.1s has
std ≈ 1.4e-17, so a `std == 0` guard returns −1s; whether rounding leaves exactly 0 depends on n,
so ex03 tests `np.ptp(X, axis=0) == 0`.
→ repo: `chapters/ch33_numpy_vectorization/solutions/ex03_broadcasting.py`

## 33.4 Vectorising loops

| Loop shape | Vectorised idiom |
|---|---|
| `if/elif` per element | `np.where`, `np.select` |
| Compare with the previous element | `x[1:] != x[:-1]`, `np.diff` |
| Running max / sum | `np.maximum.accumulate`, `np.cumsum` |
| Window sums | prefix sums `c[w:] - c[:-w]` (→ §10.8), `sliding_window_view` |
| Row-wise dot products | `np.einsum("ij,ij->i", A, B)` |

**Worked problem 1: maximum drawdown (ex04).** Largest drop from a running peak,
max(peak_i − price_i); empty → 0.

1. **Python loop**: O(n) time, O(1) memory, interpreted per element.
2. **`itertools.accumulate(prices, max)`**: running peaks with the loop in C, but one Python
   `max` call per element; O(n) memory. *Why move up from 1*: shorter, less bytecode.
   (`np.vectorize` maps a stateless function, so it cannot carry the peak.)
3. **`np.maximum.accumulate`**: every peak at once, O(n) in C, O(n) temporaries. *Why move up
   from 2*: no Python per element (ex04 times rungs 1–3 on 200,000 prices, prints booleans).

```python
import numpy as np


def drawdown_loop(prices):                   # rung 1: O(n), interpreted
    peak, best = -np.inf, 0.0
    for p in prices:
        peak = max(peak, p)
        best = max(best, peak - p)
    return float(best)


def drawdown(prices):                        # rung 3: O(n) in C, O(n) temporaries
    p = np.asarray(prices, dtype=float)
    if p.size == 0:
        return 0.0
    return float((np.maximum.accumulate(p) - p).max())


walk = 100 + np.cumsum(np.random.default_rng(42).normal(size=5_000))
print(drawdown([3, 5, 1, 4, 0.5]), drawdown([]), np.isclose(drawdown(walk), drawdown_loop(walk)))
v = np.array([-1.0, 0.0, 4.0])
print(np.log(v, out=np.zeros_like(v), where=v > 0))   # log only where valid
```

```text
4.5 0.0 True
[0.         0.         1.38629436]
```

**Wrong but tempting:** `p.max()` (global, not running, peak); `np.where(v > 0, np.log(v), 0)`,
which evaluates `log` everywhere and warns (use `where=`). Truly sequential loops (EWMA) stay loops
(ex10). **Edge cases:** empty, length 1, all rising, int input.
→ repo: `chapters/ch33_numpy_vectorization/solutions/ex04_vectorize_loops.py`

## 33.5 Aggregations along axes

`axis=k` *removes* axis k: for X (n, d), `axis=0` gives (d,), `axis=1` gives (n,); `keepdims=True`
keeps a size-1 axis that broadcasts back. NaN poisons `sum`/`max`/`argmax`; `nan*` versions skip it.

```python
import numpy as np

X = np.array([[1.0, 2.0, 3.0], [4.0, np.nan, 6.0]])
print(X.sum(axis=0), np.nansum(X, axis=0), np.nanmean(X, axis=1, keepdims=True).shape)
print(np.bincount([0, 2, 0], weights=[1.0, 5.0, 3.0], minlength=4))   # group-by, O(n + G)
c = np.zeros(3, dtype=int)
c[[0, 0, 2]] += 1                            # buffered: index 0 counted once
print(c)
```

```text
[ 5. nan  9.] [5. 2. 9.] (2, 1)
[4. 0. 5. 0.]
[1 0 1]
```

`np.add.at(c, idx, 1)` counts repeats. Group-by (ex05): mask per group O(nG) → `bincount` O(n + G).

**Worked problem 2: stable softmax (ex09).** softmax(z)ᵢ = e^{zᵢ} / Σⱼ e^{zⱼ} per row of a batch.

1. **Direct**: O(n); `exp` overflows past z ≈ 709.78 (float64; ≈ 88.7 float32): inf/inf = NaN.
2. **Global max shift**: a row far below it underflows to 0/0. *Why move up from 1*:
   softmax(z) = softmax(z − c), so no overflow.
3. **Per-row max, `keepdims`**: each row's largest term is e⁰ = 1, denominators ≥ 1; O(n) time
   and memory. *Why move up from 2*: correct for every row.

```python
import numpy as np


def softmax(z, axis=-1):
    z = np.asarray(z, dtype=float)
    e = np.exp(z - z.max(axis=axis, keepdims=True))   # each slice's largest term is exp(0) = 1
    return e / e.sum(axis=axis, keepdims=True)


batch = np.array([[1000.0, 1001.0], [1.0, 2.0]])
with np.errstate(over="ignore", invalid="ignore"):
    naive = np.exp(batch) / np.exp(batch).sum(axis=1, keepdims=True)
    g = np.exp(batch - batch.max())                   # one global max for the batch
    g = g / g.sum(axis=1, keepdims=True)
print(naive.round(4).tolist(), g.round(4).tolist())
print(softmax(batch).round(4).tolist(), softmax([0.0, -np.inf, 0.0]))
```

```text
[[nan, nan], [0.2689, 0.7311]] [[0.2689, 0.7311], [nan, nan]]
[[0.2689, 0.7311], [0.2689, 0.7311]] [0.5 0.  0.5]
```

**Wrong but tempting:** dropping `keepdims` (the max broadcasts along the wrong axis);
`log(softmax(z))` for a loss (use log-sum-exp, → §35.10). **Edge cases:** −inf entries get 0; an
all −inf row gives NaN; any axis; temperature z/T, T > 0.
→ repo: `chapters/ch33_numpy_vectorization/solutions/ex05_axis_aggregations.py`,
`chapters/ch33_numpy_vectorization/solutions/ex09_softmax.py`

## 33.6 Linear algebra: dot, matmul, norms, inverse, solve

| Need | Use | Note |
|---|---|---|
| Matrix product | `A @ B` (`np.matmul`) | batches over leading axes: (4, 2, 3) @ (4, 3, 5) → (4, 2, 5) |
| `np.dot` on N-D arrays | avoid | the same inputs give (4, 2, 4, 5) |
| Solve Ax = b | `np.linalg.solve` | LU, ~2n³/3 flops; `inv(A) @ b` costs ~3× and rounds worse |
| Least squares | `np.linalg.lstsq(X, y, rcond=None)` | SVD; the normal equations square the condition number |
| Is it solvable? | `np.linalg.cond(A)` | a large value (e.g. > 1e12) means lost digits |
| Norms | `np.linalg.norm(x, ord, axis=)` | L2 by default; Frobenius for matrices |

For 1-D `u`, `u @ u` is a scalar. ex12 climbs Cramer's rule (O(n⁴) with LU determinants) → `inv` →
`solve`, and hand-writes Gaussian elimination with partial pivoting. Refresher: §35.1; SVD: §36.8.
→ repo: `chapters/ch33_numpy_vectorization/solutions/ex12_linear_solve.py`

## 33.7 Reshape, transpose, stack, concatenate

`transpose` and `reshape` of a contiguous array are views (new strides); a reshape that strides
cannot express (e.g. flattening a transpose) copies. `stack` adds an axis, `concatenate` joins along one; `x[:, None]`,
`expand_dims`, `squeeze` add or drop size-1 axes.

```python
import numpy as np

m = np.arange(6).reshape(2, 3)
print(m.T.reshape(-1), np.shares_memory(m, m.reshape(3, 2)), np.shares_memory(m, m.T.reshape(-1)))
u, v = np.array([1, 2, 3]), np.array([4, 5, 6])
print(np.stack([u, v]).shape, np.stack([u, v], axis=1).shape, np.concatenate([u, v]).shape)


def patchify(img, p):                        # (H, W, C) -> (num_patches, p*p*C)
    H, W, C = img.shape
    x = img.reshape(H // p, p, W // p, p, C).transpose(0, 2, 1, 3, 4)
    return x.reshape(-1, p * p * C)          # non-contiguous: this reshape copies


print(patchify(np.arange(16).reshape(4, 4, 1), 2).tolist())
```

```text
[0 3 1 4 2 5] True False
(2, 3) (3, 2) (6,)
[[0, 1, 4, 5], [2, 3, 6, 7], [8, 9, 12, 13], [10, 11, 14, 15]]
```

**Wrong but tempting:** `img.reshape(-1, p*p*C)` with no transpose: right shape, but each
"patch" is a strip of one row. ex13 also pads ragged batches with a mask; ex11 does HWC → CHW,
pooling via `reshape(H//2, 2, W//2, 2).mean(axis=(1, 3))`, and uint8 clipping.
→ repo: `chapters/ch33_numpy_vectorization/solutions/ex13_reshape_stack.py`,
`chapters/ch33_numpy_vectorization/solutions/ex11_image_ops.py`

## 33.8 Random numbers and seeding

Use a local `np.random.default_rng(seed)` (PCG64), not global `np.random.seed`, which any other
caller's draws disturb. Workers: `SeedSequence(seed).spawn(k)`. Same seed and NumPy version give
the same numbers; `Generator` methods may change across releases (NEP 19), so pin the version.

```python
import numpy as np

rng = np.random.default_rng(2024)
print(rng.random(2).round(4), rng.integers(0, 10, size=5), rng.permutation(6))
a, b = np.random.default_rng(7).normal(size=3), np.random.default_rng(7).normal(size=3)
print(np.array_equal(a, b))
streams = [np.random.default_rng(s) for s in np.random.SeedSequence(99).spawn(2)]
print([g.integers(0, 100, size=3).tolist() for g in streams])
x = np.random.default_rng(1).exponential(2.0, size=200)
idx = np.random.default_rng(42).integers(0, x.size, size=(2_000, x.size))
print(round(float(x[idx].mean(axis=1).std()), 4))      # bootstrap standard error
```

```text
[0.6758 0.2143] [3 3 9 7 9] [1 2 5 4 3 0]
True
[[35, 3, 54], [80, 78, 43]]
0.1548
```

`integers` excludes `high`. The (B, n) bootstrap costs O(Bn) memory (→ §35.5).
→ repo: `chapters/ch33_numpy_vectorization/solutions/ex14_random_seeding.py`

## 33.9 Implementing distance matrices and similarity in NumPy

**Worked problem 3: pairwise distances (ex06).** A (m, d), B (n, d): return D (m, n),
D[i, j] = ‖A[i] − B[j]‖, and each A row's nearest B row.

1. **Double loop**: O(mnd) time, O(mn) memory, m·n Python iterations.
2. **3-D broadcast** `A[:, None, :] - B[None, :, :]`: O(mnd) in C, **(m, n, d) temporary**.
   *Why move up from 1*: no Python per pair.
3. **Gram trick** ‖a‖² + ‖b‖² − 2a·b: one BLAS matmul, **O(mn) memory**. *Why move up from 2*: at
   m = n = 5000, d = 512 the float64 temporary is 102.4 GB; the result is 200 MB.

```python
import numpy as np


def pairwise_broadcast(A, B):                # rung 2: (m, n, d) temporary
    return np.sqrt(((A[:, None, :] - B[None, :, :]) ** 2).sum(axis=-1))


def pairwise_gram(A, B):                     # rung 3: one matmul, O(mn) memory
    A, B = np.asarray(A, dtype=float), np.asarray(B, dtype=float)
    sq = (A**2).sum(1)[:, None] + (B**2).sum(1)[None, :] - 2.0 * (A @ B.T)
    np.maximum(sq, 0.0, out=sq)              # cancellation can leave tiny negatives
    return np.sqrt(sq)


rng = np.random.default_rng(0)
A, B = rng.normal(size=(4, 3)), rng.normal(size=(5, 3))
loop = np.array([[np.linalg.norm(a - b) for b in B] for a in A])     # rung 1
print(np.allclose(pairwise_broadcast(A, B), loop), np.allclose(pairwise_gram(A, B), loop))
print(pairwise_gram(A, B).argmin(axis=1))    # nearest row of B for each row of A
far = rng.normal(size=(5, 2)) + 1e8          # far from the origin
exact = pairwise_broadcast(far, far)
c = far - far.mean(axis=0)                   # distances ignore translation
print(np.allclose(pairwise_gram(far, far), exact), np.allclose(pairwise_gram(c, c), exact))
```

```text
True True
[1 1 4 1]
False True
```

Far from the origin the Gram form subtracts numbers near 10¹⁶ to get distances near 1: every
digit is lost; centre first. **Cosine (ex07):** divide rows by their L2 norms (zero norm → 1, so a
zero vector scores 0), `A_hat @ B_hat.T`, clip to [−1, 1]. **Wrong but tempting:** no clip
at 0 (`sqrt(-1e-15)` is NaN); trusting the Gram diagonal of D(A, A) to be 0 (ex06 uses
`fill_diagonal`); `A @ B` for `A @ B.T`. **Edge cases:** m or n = 0 → empty result, but
`nearest_neighbor` raises ValueError for n = 0; duplicates are exactly 0 apart by broadcasting, but
Gram leaves a norm-scaled residue (3.4e-7 in ex06's tests); ties go to the lower
index; ints → float. **Follow-ups:** 10⁶ × 10⁶ → chunk rows or ANN (→ §40.7); k-NN, k-means
(→ §36.3, §36.4).
→ repo: `chapters/ch33_numpy_vectorization/solutions/ex06_pairwise_distances.py`,
`chapters/ch33_numpy_vectorization/solutions/ex07_cosine_similarity.py`

## 33.10 Practice set

The 14 exercises below. Drill ex04, ex06, ex09, ex13 (20 min each), saying every shape aloud.

## Interviewer's view

- **Rewarded:** shapes first; a loop reference plus `np.allclose`; the largest temporary named;
  empty, NaN, zero-vector and overflow cases.
- **Penalised:** `np.vectorize` sold as speed; `(n,)` vs `(n, 1)` bugs; unmeasured speed-ups.

## Exercises

All in `chapters/ch33_numpy_vectorization/`.

| ID | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | Array fundamentals | ★ | dtypes, safe sum |
| ex02 | Indexing and top-k | ★ | masks, `argpartition` |
| ex03 | Broadcasting rules | ★ | shape rule |
| ex04 | Vectorising loops | ★ | `select`, `accumulate` |
| ex05 | Axis aggregations | ★ | `nan*`, `bincount` |
| ex06 | Pairwise distances | ★ | Gram trick |
| ex07 | Cosine similarity | ★ | normalise + matmul |
| ex08 | One-hot encoding | ★ | fancy assignment |
| ex09 | Stable softmax | ★ | per-axis max |
| ex10 | Moving average | ★ | prefix sums |
| ex11 | Image operations | ◆ | uint8 clip, pooling |
| ex12 | Linear solve | ★ | `solve`, `lstsq` |
| ex13 | Batches and patches | ◆ | reshape, transpose |
| ex14 | Random seeding | ★ | `default_rng`, `spawn` |

## Checkpoint quiz

1. What is the shape of `np.ones(3) + np.ones((3, 1))`?
2. Does `a[a > 0] += 1` modify `a`? Does `b = a[a > 0]; b += 1`?
3. Why can Gram-trick distances come out as NaN?
4. Why is one global max not enough for a batch softmax?
5. In NumPy 2, what are `np.array([250], np.uint8) + 10` and `+ 300`?

<details>
<summary>Answers</summary>

1. (3, 3): (3,) acts as (1, 3), the (n,) vs (n, 1) bug.
2. Yes (index left of `=`); no (the mask copied).
3. Cancellation gives −1e-15: clip at 0; centre far data.
4. Rows far below it give 0/0: use per-row max with `keepdims`.
5. `[4]` (it stays uint8 and wraps) and `OverflowError`.

</details>

## Summary card

- Shapes first. Slices are views; masks and fancy indexes copy; an index left of `=` writes in place.
- Broadcasting: right-align, then each pair of sizes is equal or 1. Watch (n,) vs (n, 1); use `keepdims`.
- NumPy 2: weak Python scalars; `sum` widens small ints but elementwise ops don't; int64 wraps.
- Loops → `where`/`select`, shifted slices, `accumulate`, `einsum`, `bincount`. `np.vectorize` is a loop.
- NaN → `nan*`; constant column → `ptp == 0`. Softmax: per-axis max. Distances: Gram, clip at 0.
- Use `solve`, not `inv`; `@`, not N-D `np.dot`. Random: `default_rng`, `SeedSequence.spawn`.
