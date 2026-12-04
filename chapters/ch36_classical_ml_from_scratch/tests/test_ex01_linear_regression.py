import numpy as np
import pytest


def test_example(load):
    m = load("ex01_linear_regression")
    w, b = m.fit_normal_equation(np.array([[0.0], [1.0], [2.0]]), np.array([1.0, 3.0, 5.0]))
    assert np.allclose(w, [2.0]) and np.isclose(b, 1.0)


def test_gradient_descent_matches_normal_equation(load):
    m = load("ex01_linear_regression")
    X, y = m.make_data(n=150, seed=3)
    w_ne, b_ne = m.fit_normal_equation(X, y)
    w_gd, b_gd, losses = m.fit_gradient_descent(X, y, lr=0.1, epochs=800)
    assert np.allclose(np.r_[w_gd, b_gd], np.r_[w_ne, b_ne], atol=1e-6)
    assert all(a >= b - 1e-12 for a, b in zip(losses, losses[1:]))     # monotone for a safe lr


def test_inverse_and_lstsq_agree_with_solve(load):
    m = load("ex01_linear_regression")
    X, y = m.make_data(seed=1)
    w1, b1 = m.fit_normal_equation(X, y)
    w2, b2 = m.fit_normal_equation_inverse(X, y)
    theta = np.linalg.lstsq(np.hstack([X, np.ones((len(y), 1))]), y, rcond=None)[0]
    assert np.allclose(np.r_[w1, b1], np.r_[w2, b2]) and np.allclose(np.r_[w1, b1], theta)


def test_recovers_noise_free_weights(load):
    m = load("ex01_linear_regression")
    X, y = m.make_data(noise=0.0, seed=2)
    w, b = m.fit_normal_equation(X, y)
    assert np.allclose(w, m.TRUE_W) and np.isclose(b, m.TRUE_B)
    assert m.r2_score(y, m.predict(X, w, b)) == pytest.approx(1.0)
    assert m.mse(y, m.predict(X, w, b)) == pytest.approx(0.0, abs=1e-20)


def test_duplicate_column_is_singular(load):
    # Whether solve raises here depends on LAPACK rounding, so test the rank and lstsq instead.
    m = load("ex01_linear_regression")
    X, y = m.make_data()
    Xb = np.hstack([X, X[:, :1], np.ones((len(y), 1))])
    assert np.linalg.matrix_rank(Xb) < Xb.shape[1]
    theta = np.linalg.lstsq(Xb, y, rcond=None)[0]
    w_full, b_full = m.fit_normal_equation(X, y)
    assert theta[0] == pytest.approx(theta[3])                   # equal split
    assert theta[0] + theta[3] == pytest.approx(w_full[0])       # same fit as without the copy
    assert np.allclose(theta[1:3], w_full[1:]) and theta[4] == pytest.approx(b_full)


def test_large_learning_rate_diverges(load):
    m = load("ex01_linear_regression")
    X, y = m.make_data()
    _, _, losses = m.fit_gradient_descent(X, y, lr=1.5, epochs=20)
    assert losses[-1] > 1e6 * losses[0]
