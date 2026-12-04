# Chapter 36. Classical ML from Scratch

★ Core · Tracks M, L · Study time ≈ 8 h · Prerequisites: §33.9 (distance matrices), §35.2
(gradient check), §35.10 (stable losses), §35.11 (cross-validation)

**Learning objectives**

- Implement each classical model in NumPy and state its training and inference cost.
- Train by closed form where one exists, by gradient descent otherwise, and prove they agree.
- Handle the probed edge cases: singular XᵀX, k > n, duplicates, empty clusters, unseen words.
- Build SGD, momentum, RMSprop and Adam; explain L1 vs L2, schedules and clipping.

> **Recognise it**
>
> | Signal | Reach for |
> |---|---|
> | "fit a line, no sklearn" | `solve` the normal equations, then GD (§36.1) |
> | "probability of a class" | sigmoid / softmax from logits (§36.2) |
> | "similar items", "group without labels" | kNN (§36.3); k-means++ (§36.4) |
> | "explainable rules"; "more accurate" | tree (§36.5); forest (§36.6) |
> | "text, tiny data"; "too many features" | NB (§36.7); PCA (§36.8), lasso (§36.10) |

Metrics: → §35.7–§35.8. Splits and leakage: → §35.11.

## 36.1 Linear regression (closed form and gradient descent)

Minimising the MSE of ŷ = Xw + b sets (2/n)Xᵀ(Xw − y) to zero: the **normal equations**
XᵀXθ = Xᵀy, with a ones column for b.

**Worked problem 1 — Fit it two ways and prove they agree.** Rung 1, `inv(XᵀX) @ Xᵀy`:
O(nd² + d³); the inverse adds rounding error for nothing. Rung 2, `np.linalg.solve`: same cost,
one LU factorisation, more accurate, but it still forms XᵀX, whose condition number is κ(X)².
For ill-conditioned X use `lstsq` (SVD) or QR on X itself, which work with κ(X). Rung 3,
gradient descent: O(nd) per epoch, O(d) memory. Move up when d³ is too slow, data streams in,
or no closed form exists (most later models).

```python
import numpy as np

rng = np.random.default_rng(0)
X = rng.normal(size=(200, 3))
y = X @ np.array([2.0, -3.0, 0.5]) + 4.0 + 0.5 * rng.normal(size=200)
Xb = np.hstack([X, np.ones((200, 1))])              # bias as a column of ones

theta_ne = np.linalg.solve(Xb.T @ Xb, Xb.T @ y)     # O(nd² + d³), no inverse

theta = np.zeros(4)
for _ in range(500):                                # O(nd) per epoch
    grad = (2 / len(y)) * Xb.T @ (Xb @ theta - y)   # ∇ of mean squared error
    theta -= 0.1 * grad
print(np.round(theta_ne, 4).tolist(), np.allclose(theta, theta_ne))
```

```text
[1.955, -3.0481, 0.5265, 3.9819] True
```

GD needs lr < 2/λ_max of the Hessian (2/n)XᵀX, so standardise first; in the repo lr = 1.5 diverges
(MSE 27.53 → 8.565e+12 in 20 epochs). **Edge cases:** a duplicated column, a constant feature
(collinear with the bias) or n < d makes XᵀX singular. Depending on rounding, `solve` then raises
`LinAlgError` or silently returns non-unique weights, so check `np.linalg.matrix_rank` (repo: 4 of
5 with a duplicate) or use `lstsq`, which returns the minimum-norm fit (duplicate: 0.9775 /
0.9775). **Wrong but tempting:** no bias column; the inverse "because it is the formula"; MSE/2's
gradient with MSE's loss. **Follow-ups:** ridge makes XᵀX + λI invertible (§36.10); QR solves Rθ =
Qᵀy.
→ repo: `chapters/ch36_classical_ml_from_scratch/solutions/ex01_linear_regression.py`

## 36.2 Logistic regression and softmax regression

Logistic: p = σ(Xw + b), BCE loss: convex, but ∇ = 0 has no closed form, so GD at O(nd) per
epoch (Newton/IRLS: O(nd² + d³) per step). The gradient keeps
linear regression's shape: ∇w = Xᵀ(p − y)/n. Compute the loss from logits, softplus(z) − yz
(→ §35.10): logit 1000 with label 0 costs 1000.0, not inf. Check the gradient numerically
(→ §35.2). Without L2, ‖w‖ grows forever on separable data.

Softmax (K classes): max-shifted softmax per row, loss −log P[i, yᵢ] via log-softmax, gradient
Xᵀ(P − Y)/n with Y one-hot: O(ndk) per epoch, no class loop. With W = 0 the first loss is log K
(repo: 1.0986); with K = 2 it is the sigmoid of z₁ − z₀. **Wrong but tempting:** MSE on sigmoid
outputs (non-convex); clipping probabilities; `log(softmax(z))`; quoting train accuracy.
→ repo: `chapters/ch36_classical_ml_from_scratch/solutions/ex02_logistic_regression.py`,
`chapters/ch36_classical_ml_from_scratch/solutions/ex03_softmax_regression.py`

## 36.3 k-nearest neighbours

No training; all cost is at query time. Rung 1 loops over (query, train) pairs: O(qnd) in
Python. Rung 2 expands ‖a − b‖² = ‖a‖² + ‖b‖² − 2a·b into one matmul (→ §33.9): the same
arithmetic in BLAS, O(qn) memory, identical predictions. Rung 3, an index (KD-tree, or ANN
→ §40.7), avoids touching all n points per query.

Ties need a rule: a stable `argsort` (lower training index wins) and `bincount(votes).argmax()`
(smaller label wins). `argpartition` is O(n) per query but leaves tie order unspecified. Clip D
at 0 (cancellation), and raise when k is outside [1, n]. Scale features: in the repo one noise
feature at scale 1000 cuts accuracy from 0.92 to 0.58.
→ repo: `chapters/ch36_classical_ml_from_scratch/solutions/ex04_knn.py`

## 36.4 k-means clustering

Lloyd's algorithm alternates assignment (argmin over (n, k) distances, O(nkd)) and update
(means, O(nd)); neither raises the inertia Σ‖xᵢ − μ_c(i)‖², so it stops at a local minimum.

**Worked problem 2 — Robust k-means.** Rung 1, random centres and one run, can put two centres
in one blob. Rung 2 runs R restarts and keeps the lowest inertia, at R× the cost. Rung 3,
**k-means++**, samples each new centre with probability ∝ D(x)², the squared distance to the
nearest chosen centre. Seeding costs O(nkd), and the expected inertia is within O(log k) of the
optimum. Traps: two empty clusters re-seeded at the *same*
farthest point, and ΣD² = 0 when points are duplicated.

```python
import numpy as np

def kmeans_pp(X, k, rng):
    C = [X[rng.integers(len(X))]]
    d2 = ((X - C[0]) ** 2).sum(1)
    for _ in range(1, k):
        p = d2 / d2.sum() if d2.sum() > 0 else None   # all points already centres: uniform
        C.append(X[rng.choice(len(X), p=p)])
        d2 = np.minimum(d2, ((X - C[-1]) ** 2).sum(1))
    return np.array(C)

def kmeans(X, k, C=None, seed=0, iters=100):
    if not 1 <= k <= len(X):
        raise ValueError("need 1 <= k <= n")
    C = kmeans_pp(X, k, np.random.default_rng(seed)) if C is None else C.astype(float)
    for _ in range(iters):
        D = ((X[:, None, :] - C[None]) ** 2).sum(2)      # (n, k): O(nkd)
        lab = D.argmin(1)
        far = iter(np.argsort(-D[np.arange(len(X)), lab], kind="stable"))
        new = np.array([X[lab == j].mean(0) if (lab == j).any() else X[next(far)]
                        for j in range(k)])               # each empty cluster: a new far point
        if np.allclose(new, C):
            break
        C = new
    D = ((X[:, None, :] - C[None]) ** 2).sum(2)
    return C, D.argmin(1), D.min(1).sum()

X = np.array([[0.0], [1.0], [2.0], [10.0], [11.0], [12.0]])
C, lab, inertia = kmeans(X, 3, C=np.array([[1.0], [100.0], [200.0]]))   # 2 clusters start empty
print(sorted(C[:, 0].tolist()), inertia)
print(kmeans(np.array([[0.0, 0.0]] * 3 + [[1.0, 1.0]]), 3)[2])          # duplicates, k = 3
```

```text
[1.0, 10.5, 12.0] 2.5
0.0
```

Without the guard the second call raises "Probabilities contain NaN". Over 10 seeds on 9 blobs
(repo), k-means++ averages inertia 583.15 vs 881.28 yet loses on 2 seeds: add restarts.
**Wrong but tempting:** picking k by lowest inertia (it always falls with k; use the elbow or
silhouette). **Follow-ups:** mini-batch k-means; GMMs; IVF (→ §40.7).
→ repo: `chapters/ch36_classical_ml_from_scratch/solutions/ex05_kmeans.py`

## 36.5 Decision tree with information gain / Gini

Entropy H = −Σ p log₂ p; Gini G = 1 − Σ p². Gain = parent impurity − size-weighted child
impurity. Grow greedily; stop at max depth, purity, a minimum size or zero gain.

**Worked problem 3 — Find the best split.** Rung 1 tries each feature and each midpoint between
distinct values, recounting the classes each time: O(d·n²) per node. Rung 2 sorts each feature
once and sweeps with class-count prefix sums, so a candidate costs O(C) and the node O(d·n(log n +
C)): exact CART. Rung 3, histograms (≤ 256 bins, O(dn)), drops the sort. Nodes at one depth
partition the data: a tree costs O(depth·d·n log n), a prediction O(depth).

```python
import numpy as np

def gini_rows(counts):                       # (m, C) class counts -> (m,) Gini
    p = counts / counts.sum(1, keepdims=True)
    return 1 - (p ** 2).sum(1)

def best_split(X, y):
    n, C = len(y), y.max() + 1
    parent = gini_rows(np.bincount(y, minlength=C)[None, :])[0]
    best = None
    for f in range(X.shape[1]):
        o = np.argsort(X[:, f], kind="stable")
        xs, onehot = X[o, f], np.eye(C)[y[o]]
        left = np.cumsum(onehot, 0)[:-1]              # counts in the first i+1 samples
        right = onehot.sum(0) - left
        nl = np.arange(1, n)[:, None]
        child = (nl * gini_rows(left)[:, None] + (n - nl) * gini_rows(right)[:, None])[:, 0] / n
        gain = np.where(xs[:-1] < xs[1:], parent - child, -np.inf)   # only between distinct x
        i = int(gain.argmax())
        if gain[i] > 1e-12 and (best is None or gain[i] > best[2] + 1e-12):
            best = (f, (xs[i] + xs[i + 1]) / 2, float(gain[i]))
    return best

X = np.array([[1.0, 7.0], [2.0, 3.0], [3.0, 8.0], [4.0, 1.0], [4.0, 6.0], [6.0, 2.0]])
y = np.array([0, 0, 0, 1, 1, 1])
f, thr, g = best_split(X, y)
print(f, thr, round(g, 4), best_split(np.ones((4, 1)), np.array([0, 1, 0, 1])))
```

```text
0 3.5 0.5 None
```

**Edge cases** (all match the repo): all-identical X or a single class → a leaf with the
majority label; n = 1 → no split; x equal to a threshold goes left (`<=`), and thresholds are
midpoints, so no training point sits on one. The brute-force rung agrees on tie-heavy data.
Depth sets variance: train/test 0.965/0.90 at depth 3, 1.00/0.84 at depth 12. Entropy and Gini
give similar accuracy but choose different root thresholds on feature x0 (6.005 vs 3.915).
**Wrong but tempting:** a threshold between equal values; splitting by misclassification rate
(flat for many useful splits). **Follow-ups:** categorical features (which subsets of levels to
try?); missing values (send them down a learned default branch).
→ repo: `chapters/ch36_classical_ml_from_scratch/solutions/ex06_decision_tree.py`

## 36.6 Random forest basics ◆

**Bagging** averages B deep (high-variance) trees on bootstrap resamples. With correlation ρ the
variance of the average is ρσ² + (1 − ρ)σ²/B: more trees cannot remove ρσ². A **random forest**
also samples m ≈ √d features *at each split* to lower ρ. Training is B × O(depth·m·n log n),
parallel; prediction O(B·depth). Each bootstrap misses ≈ 1/e of the rows: scoring a row only with
trees that never saw it is a free **out-of-bag** estimate. Repo: a deep tree tests at 0.735,
bagging at 0.855, a forest at 0.845 (5 features leave little correlation to remove). **Wrong but
tempting:** sampling features once per tree; OOB scored with every tree; "more trees overfit"
(depth does).
→ repo: `chapters/ch36_classical_ml_from_scratch/solutions/ex07_random_forest.py`

## 36.7 Naive Bayes

Predict argmax_c log P(c) + Σⱼ log P(xⱼ | c), assuming features independent given the class.
Training is one O(nd) pass; prediction O(Cd).

| Variant | log P(xⱼ \| c) | Smoothing |
|---|---|---|
| Gaussian | −½ log(2πσ²_cj) − (xⱼ − μ_cj)²/(2σ²_cj) | add ε · max variance |
| Multinomial (counts) | xⱼ · log((N_cj + α)/(N_c + αV)) | α = 1: Laplace |

Stay in log space: in the repo the product of 1,000 densities is 0 for both classes, while the
log-likelihoods (−1287.5 vs −1775.9) still rank them. The classic trap: a ham-like email
contains "free", which no training ham used. With α = 0 that word's log 0 vetoes ham (the repo
predicts spam); α = 1 restores ham. Zero variance breaks the Gaussian case differently:
−½log 0 − (x − μ)²/0 is +inf − inf = NaN, and `argmax` silently picks the NaN class (repo: the
wrong class wins); adding ε · max variance fixes it. NB's argmax is often right while its
probabilities are poorly calibrated (→ §35.7).
→ repo: `chapters/ch36_classical_ml_from_scratch/solutions/ex08_gaussian_naive_bayes.py`

## 36.8 PCA via SVD

Centre X and take the thin SVD, `U, S, Vt = np.linalg.svd(X - X.mean(0), full_matrices=False)`.
Rows of Vt are the directions, S²/(n − 1) their variances, (X − x̄)Vtₖᵀ the scores; choose k
by cumulative explained variance. Ladder: (1) `eigh` of the covariance, O(nd² + d³), squares the
condition number: a true variance of 1.0e-18 comes back as 3.5e-18 (SVD: 1.0e-18). (2) The thin SVD,
O(nd·min(n, d)), is accurate and cheaper when n < d. (3) Subspace iteration finds just the top
k at O(ndk) per iteration, for large d. **Wrong but tempting:** skipping centring (the uncentred
top direction has |cos| = 0.9994 with the mean); mixed units; U instead of Vt; fitting on
train + test (§35.11); comparing methods without fixing signs.
→ repo: `chapters/ch36_classical_ml_from_scratch/solutions/ex09_pca_svd.py`

## 36.9 Optimisers from scratch: SGD, momentum, RMSprop, Adam

| Rung | Update (g = gradient) | Extra memory | Why move up to it |
|---|---|---|---|
| SGD | w −= lr·g | 0 | — |
| Momentum | v = βv + g; w −= lr·v | P | SGD zig-zags; lr capped by the steepest direction |
| RMSprop | s = ρs + (1−ρ)g²; w −= lr·g/(√s + ε) | P | one lr for every coordinate |
| Adam | m, v as above, bias-corrected | 2P | both, and the zero start |

Each step costs O(P).

```python
import numpy as np

class Adam:
    def __init__(self, lr=1e-3, b1=0.9, b2=0.999, eps=1e-8, wd=0.0):
        self.lr, self.b1, self.b2, self.eps, self.wd = lr, b1, b2, eps, wd
        self.m = self.v = None
        self.t = 0

    def step(self, w, g):                       # O(P) time, 2P extra memory
        if self.m is None:
            self.m, self.v = np.zeros_like(w), np.zeros_like(w)
        self.t += 1
        self.m = self.b1 * self.m + (1 - self.b1) * g          # momentum
        self.v = self.b2 * self.v + (1 - self.b2) * g * g      # per-coordinate scale
        m_hat = self.m / (1 - self.b1 ** self.t)               # undo the zero start
        v_hat = self.v / (1 - self.b2 ** self.t)
        w = w - self.lr * self.wd * w                          # AdamW: decoupled decay
        return w - self.lr * m_hat / (np.sqrt(v_hat) + self.eps)

g = np.array([50.0, -0.001])
print(Adam(lr=0.1).step(np.zeros(2), g).round(4).tolist(),
      Adam(lr=0.1).step(np.zeros(2), 1000 * g).round(4).tolist())
```

```text
[-0.1, 0.1] [-0.1, 0.1]
```

The first step is ≈ lr·sign(g) at any gradient scale; without bias correction it is
(1 − β₁)/√(1 − β₂) ≈ 3.16× larger. On f = ½(w₀² + 50w₁²) (repo) tuned heavy-ball reaches
f < 1e-6 in 46 steps, SGD in 223, Adam in 176: adaptive is not automatically faster.
**Wrong but tempting:** λw in the gradient called "AdamW": the penalty is divided by √v̂.
After 200 steps of ±100 gradients (repo), Adam + L2 leaves the noisy weight at 0.98 and crushes
an idle one to 0.016; AdamW decays both to ≈ 0.81. Under SGD the forms coincide. Torch: → §37.5.
→ repo: `chapters/ch36_classical_ml_from_scratch/solutions/ex10_optimizers.py`

## 36.10 Regularisation (L1/L2), learning-rate schedules, gradient clipping

| | L2 (ridge) | L1 (lasso) |
|---|---|---|
| Solution | closed form (XcᵀXc + λI)⁻¹Xcᵀyc | ISTA / coordinate descent |
| Effect | shrinks all; splits duplicate columns | exact zeros: selects features |
| Prior | Gaussian | Laplace |

Never penalise the intercept: centre, solve for w, set b = ȳ − x̄·w. Lasso ladder: subgradient
descent, O(nd) per epoch, jitters and never reaches 0.
ISTA takes a gradient step with lr = 1/L, then applies the soft threshold
S(z, t) = sign(z)·max(|z| − t, 0), which gives exact zeros. Coordinate descent solves each wⱼ
in closed form and needs no lr (glmnet, scikit-learn).

```python
import numpy as np

def soft(z, t):
    return np.sign(z) * np.maximum(np.abs(z) - t, 0)

def lasso_ista(X, y, alpha, epochs=3000):            # (1/2n)‖r‖² + alpha‖w‖₁
    xm, ym = X.mean(0), y.mean()
    Xc, yc, n = X - xm, y - ym, len(y)               # centre: b is never penalised
    lr = 1 / np.linalg.eigvalsh(Xc.T @ Xc / n).max()  # 1/L
    w = np.zeros(X.shape[1])
    for _ in range(epochs):
        w = soft(w - lr * Xc.T @ (Xc @ w - yc) / n, lr * alpha)   # gradient step, then shrink
    return w, ym - xm @ w

rng = np.random.default_rng(0)
X = rng.normal(size=(60, 30))
y = X[:, :5] @ np.array([3.0, -2.0, 1.5, -1.0, 0.5]) + 1.0 + rng.normal(size=60)
w, b = lasso_ista(X, y, 0.3)
print(int((w == 0).sum()), np.flatnonzero(w).tolist(), np.round(w[:5], 2).tolist())
```

```text
25 [0, 1, 2, 3, 4] [2.71, -1.85, 0.99, -0.73, 0.27]
```

The lasso keeps exactly the 5 true features, shrunk toward 0; ridge zeroes none and at
λ = 10⁶ leaves b = ȳ. The repo also checks ridge GD, coordinate descent and KKT.
Pick λ by k-fold CV, standardising inside folds (→ §35.11): λ = 1 beats near-OLS on fresh data
(test MSE 1.69 vs 1.92).

**Schedules.** A constant lr leaves mini-batch SGD bouncing in a ball that grows with lr; decay
shrinks it (step decay, or warm-up then cosine ½(1 + cos πp) to 0 at the last step). **Clipping**
by the *global* norm N = √Σ‖gᵢ‖² scales every gradient by min(1, max_norm/N), which keeps the
direction. Clipping by value bends it (repo: cosine 0.9887). Repo: GD on w⁴/4 from w = 5 at lr 0.1
diverges; clipped to norm 1 it reaches 0.1727. Mini-batch SGD ends 0.0951 from the closed form
with constant lr 0.1, 0.0178 with step decay, 0.0254 with warm-up + cosine (mean of 20 seeds).
**Wrong but tempting:** clipping each tensor by its own norm; clipping after `step()`; reaching lr
0 early.
→ repo: `chapters/ch36_classical_ml_from_scratch/solutions/ex11_regularization.py`,
`chapters/ch36_classical_ml_from_scratch/solutions/ex12_schedules_clipping.py`

## 36.11 Practice set

**Interviewer's view.** Shapes and costs before code; edge cases unprompted (logits, k > n,
empty clusters, α = 0, singular XᵀX); proof, not hope (GD vs closed form, sweep vs brute force,
gradient check); trade-offs named (forest vs tree, AdamW vs Adam + L2, SVD vs covariance).

### Exercises

| ID | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | Linear regression: solve vs GD | ★ | closed form vs iterative |
| ex02 | Logistic regression + gradient check | ★ | GLM + GD |
| ex03 | Softmax regression | ★ | GLM + GD |
| ex04 | k-nearest neighbours | ★ | distances + voting |
| ex05 | k-means and k-means++ | ★ | Lloyd's algorithm |
| ex06 | Decision tree (entropy / Gini) | ★ | greedy partitioning |
| ex07 | Random forest, OOB | ◆ | bagging |
| ex08 | Naive Bayes: Gaussian, multinomial | ★ | log-space generative |
| ex09 | PCA via SVD | ★ | centre + factorise |
| ex10 | SGD, momentum, RMSprop, Adam | ★ | stateful updates |
| ex11 | Ridge, lasso, k-fold λ | ★ | penalised least squares |
| ex12 | Schedules and clipping | ◆ | step-size control |

Index: `chapters/ch36_classical_ml_from_scratch/README.md`.

## Checkpoint quiz

1. Why `solve` over `inv(XᵀX) @ Xᵀy`, and what if X is singular or ill-conditioned?
2. kNN, k = 4, a 2–2 vote: which label does this chapter's code return?
3. Why can k-means++ crash on duplicate points?
4. Multinomial NB with α = 0 meets a word unseen in class c. What happens?
5. How large is Adam's first step without bias correction (default betas)?

<details>
<summary>Answers</summary>

1. Same cost, less rounding error; both square κ, so for singular or ill-conditioned X use
   `lstsq` (SVD) or QR on X (minimum-norm solution when singular).
2. The smaller label (`bincount(...).argmax()`).
3. If every point is already a centre, ΣD² = 0 and D²/ΣD² is NaN; sample uniformly.
4. log 0 = −inf: class c is vetoed whatever the other words say.
5. (1 − 0.9)/√(1 − 0.999) ≈ 3.16 × lr instead of ≈ lr.

</details>

## Summary card

- **Linear:** `solve` the normal equations; GD needs lr < 2/λ_max; `lstsq` / QR if singular or
  ill-conditioned.
- **Logistic / softmax:** losses from logits; gradient Xᵀ(p − y)/n, checked numerically.
- **kNN / k-means:** one-matmul distances, stable ties, scaling; k-means++, restarts, distinct
  re-seeds.
- **Trees / forest:** prefix-count sweep; depth sets variance; per-split features; OOB.
- **NB / PCA:** log space and Laplace α; centre, then thin SVD rather than `eigh(cov)`.
- **Training:** Adam = momentum + RMSprop + bias correction; AdamW decouples decay; L2 shrinks,
  L1 zeroes; λ by in-fold CV; decay the lr; clip by global norm.
