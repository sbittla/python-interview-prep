# Chapter 36 — Classical ML from Scratch

Manuscript: `manuscript/ch36_classical_ml_from_scratch.md`. NumPy plus the standard library only
(no scikit-learn). Every model is checked against a closed form, a brute-force rung or a hand
calculation, on seeded synthetic data.

| # | Exercise | Tier | Pattern | Rungs implemented | Section |
|---|---|---|---|---|---|
| 01 | [Linear regression: normal equations and GD](solutions/ex01_linear_regression.py) | ★ | closed form vs iterative | inverse → solve (→ lstsq on a singular matrix) → gradient descent | 36.1 |
| 02 | [Binary logistic regression + gradient check](solutions/ex02_logistic_regression.py) | ★ | GLM + GD | naive sigmoid/BCE → loss from logits → finite-difference check | 36.2 |
| 03 | [Softmax regression](solutions/ex03_softmax_regression.py) | ★ | GLM + GD | naive softmax → max-shift → vectorised (P − Y) gradient | 36.2 |
| 04 | [k-nearest neighbours](solutions/ex04_knn.py) | ★ | distances + voting | loop distances/votes → one-matmul distances; k chosen on validation | 36.3 |
| 05 | [k-means and k-means++](solutions/ex05_kmeans.py) | ★ | Lloyd's algorithm | random init → restarts → k-means++; empty-cluster re-seeding | 36.4 |
| 06 | [Decision tree (entropy / Gini)](solutions/ex06_decision_tree.py) | ★ | greedy partitioning | O(d·n²) brute split search → sorted prefix-count sweep | 36.5 |
| 07 | [Random forest](solutions/ex07_random_forest.py) | ◆ | bagging | single deep tree → bagging → feature subsampling; OOB accuracy | 36.6 |
| 08 | [Naive Bayes: Gaussian and multinomial](solutions/ex08_gaussian_naive_bayes.py) | ★ | generative, log space | product of densities → log space → variance / Laplace smoothing | 36.7 |
| 09 | [PCA via SVD](solutions/ex09_pca_svd.py) | ★ | centre + factorise | covariance eigh → thin SVD → subspace (power) iteration | 36.8 |
| 10 | [Optimisers: SGD, momentum, RMSprop, Adam](solutions/ex10_optimizers.py) | ★ | stateful updates | SGD → momentum → RMSprop → Adam / AdamW | 36.9 |
| 11 | [L2 / L1 regularisation tuned by k-fold CV](solutions/ex11_regularization.py) | ★ | penalised least squares | ridge closed form ≡ GD; lasso subgradient → ISTA → coordinate descent | 36.10 |
| 12 | [LR schedules and gradient clipping](solutions/ex12_schedules_clipping.py) | ◆ | step-size control | lower lr → clip by value → clip by global norm; step / warm-up cosine | 36.10 |

Stated conventions:
- linear models carry an unpenalised intercept b; ridge objective (1/n)‖r‖² + (lam/n)‖w‖²,
  lasso (1/(2n))‖r‖² + alpha‖w‖₁ (scikit-learn's scaling);
- ties: kNN distance ties → lower training index, vote ties → smallest label (also forests);
  tree splits are `x[f] <= threshold` at midpoints, first best (feature, threshold) wins;
- variances: PCA explained variance uses ddof=1, Gaussian NB the MLE (ddof=0);
- PCA component signs: the largest-|·| entry of each component is positive;
- invalid sizes raise ValueError: k outside [1, n] (kNN, k-means), k > min(n, d) (PCA),
  max_features > d (forest), warmup ∉ [1, total).

## How to run

```bash
OPENBLAS_NUM_THREADS=4 .venv/Scripts/python chapters/ch36_classical_ml_from_scratch/solutions/ex05_kmeans.py
.venv/Scripts/python -m pytest chapters/ch36_classical_ml_from_scratch                    # reference solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch36_classical_ml_from_scratch   # your stubs
.venv/Scripts/python tools/run_all.py --chapter 36                                        # regenerate outputs/
```

Work in `exercises/` (stubs raise `NotImplementedError` and keep the statement, hints,
wrong-but-tempting answers and follow-ups, but not the approach ladder); compare with
`solutions/`; expected program output is in `outputs/`.
