import numpy as np
import pytest


def test_soft_threshold(load):
    m = load("ex11_regularization")
    assert m.soft_threshold(np.array([-3.0, 0.5, 2.0, -1.0]), 1.0).tolist() == [-2.0, 0.0, 1.0, 0.0]


def test_ridge_gd_matches_closed_form(load):
    m = load("ex11_regularization")
    X, y, _ = m.make_data(seed=2)
    for lam in (0.5, 5.0, 50.0):
        w1, b1 = m.ridge_closed_form(X, y, lam)
        w2, b2 = m.ridge_gd(X, y, lam)
        assert np.allclose(np.r_[w1, b1], np.r_[w2, b2], atol=1e-6)


def test_lam_zero_is_ols_and_large_lam_gives_mean(load):
    m = load("ex11_regularization")
    X, y, _ = m.make_data(seed=3)
    w, b = m.ridge_closed_form(X, y, 0.0)
    theta = np.linalg.lstsq(np.hstack([X, np.ones((len(y), 1))]), y, rcond=None)[0]
    assert np.allclose(np.r_[w, b], theta)
    w, b = m.ridge_closed_form(X, y, 1e9)
    assert np.abs(w).max() < 1e-5 and b == pytest.approx(y.mean(), abs=1e-4)   # bias not shrunk


def test_ridge_shrinks_monotonically_and_never_zeroes(load):
    m = load("ex11_regularization")
    X, y, _ = m.make_data()
    norms = [np.linalg.norm(m.ridge_closed_form(X, y, lam)[0]) for lam in (0.0, 1.0, 10.0, 100.0)]
    assert all(a > b for a, b in zip(norms, norms[1:]))
    assert np.all(m.ridge_closed_form(X, y, 100.0)[0] != 0)


def test_ridge_duplicate_column_splits_weight(load):
    m = load("ex11_regularization")
    X, y, _ = m.make_data(seed=4)
    Xd = np.hstack([X, X[:, :1]])
    w, _ = m.ridge_closed_form(Xd, y, 1.0)
    assert w[0] == pytest.approx(w[-1])


def test_lasso_solvers_agree_and_satisfy_kkt(load):
    m = load("ex11_regularization")
    X, y, _ = m.make_data(seed=5)
    alpha = 0.2
    w_cd, b_cd = m.lasso_cd(X, y, alpha)
    w_is, b_is = m.lasso_ista(X, y, alpha, epochs=5000)
    assert np.allclose(w_cd, w_is, atol=1e-6) and b_cd == pytest.approx(b_is, abs=1e-6)
    Xc, yc = X - X.mean(axis=0), y - y.mean()
    corr = Xc.T @ (yc - Xc @ w_cd) / len(y)
    nz = w_cd != 0
    assert np.allclose(corr[nz], alpha * np.sign(w_cd[nz]), atol=1e-6)
    assert np.all(np.abs(corr[~nz]) <= alpha + 1e-9)


def test_lasso_recovers_support_subgradient_does_not_zero(load):
    m = load("ex11_regularization")
    X, y, _ = m.make_data()
    assert np.flatnonzero(m.lasso_cd(X, y, 0.3)[0]).tolist() == [0, 1, 2, 3, 4]
    assert int((m.lasso_ista(X, y, 0.3)[0] == 0).sum()) == 25
    assert int((m.lasso_subgradient(X, y, 0.3)[0] == 0).sum()) == 0


def test_alpha_max(load):
    m = load("ex11_regularization")
    X, y, _ = m.make_data(seed=6)
    am = m.alpha_max(X, y)
    assert np.all(m.lasso_cd(X, y, 1.001 * am)[0] == 0)
    assert np.all(m.lasso_ista(X, y, 1.001 * am)[0] == 0)
    assert np.count_nonzero(m.lasso_cd(X, y, 0.95 * am)[0]) >= 1


def test_lasso_constant_column(load):
    m = load("ex11_regularization")
    X, y, _ = m.make_data(seed=7)
    X[:, 10] = 4.0
    assert m.lasso_cd(X, y, 0.3)[0][10] == 0.0


@pytest.mark.parametrize("n, k", [(10, 3), (7, 7), (60, 5)])
def test_kfold_partition(load, n, k):
    m = load("ex11_regularization")
    splits = m.kfold_indices(n, k, seed=1)
    assert sorted(np.concatenate([va for _, va in splits]).tolist()) == list(range(n))
    for tr, va in splits:
        assert not set(tr.tolist()) & set(va.tolist()) and len(tr) + len(va) == n


@pytest.mark.parametrize("k", [1, 11])
def test_kfold_invalid(load, k):
    m = load("ex11_regularization")
    with pytest.raises(ValueError):
        m.kfold_indices(10, k)


def test_cv_prefers_some_regularisation_on_wide_data(load):
    m = load("ex11_regularization")
    X, y, _ = m.make_data()
    assert m.cv_mse(X, y, 1.0) < m.cv_mse(X, y, 0.01)
    assert m.cv_mse(X, y, 1.0) < m.cv_mse(X, y, 100.0)
