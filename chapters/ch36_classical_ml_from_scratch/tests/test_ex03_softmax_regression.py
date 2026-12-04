import numpy as np
import pytest


def test_example(load):
    m = load("ex03_softmax_regression")
    assert np.round(m.softmax(np.array([[1000.0, 1000.0, 0.0]])), 4).tolist() == [[0.5, 0.5, 0.0]]


def test_softmax_rows_sum_to_one_and_shift_invariant(load):
    m = load("ex03_softmax_regression")
    Z = np.random.default_rng(0).normal(scale=50, size=(10, 4))
    P = m.softmax(Z)
    assert np.allclose(P.sum(axis=1), 1.0) and np.all(P >= 0)
    assert np.allclose(P, m.softmax(Z + 123.0))
    assert np.allclose(np.exp(m.log_softmax(Z)), P)


def test_initial_loss_is_log_k_and_decreases(load):
    m = load("ex03_softmax_regression")
    X, y = m.make_data(seed=2)
    _, _, losses = m.fit(X, y, 3, epochs=50)
    assert losses[0] == pytest.approx(np.log(3))
    assert losses[-1] < 0.5 * losses[0]


def test_gradient_matches_finite_differences(load):
    m = load("ex03_softmax_regression")
    rng = np.random.default_rng(4)
    X, y, k = rng.normal(size=(30, 2)), rng.integers(0, 3, size=30), 3
    W = rng.normal(size=(2, 3))
    Y = m.one_hot(y, k)
    loss = lambda W_: float(-np.mean(np.sum(Y * m.log_softmax(X @ W_), axis=1)))
    analytic = X.T @ (m.softmax(X @ W) - Y) / len(y)
    num = np.zeros_like(W)
    for idx in np.ndindex(W.shape):
        E = np.zeros_like(W)
        E[idx] = 1e-5
        num[idx] = (loss(W + E) - loss(W - E)) / 2e-5
    assert np.allclose(analytic, num, atol=1e-8)


def test_separable_three_classes(load):
    m = load("ex03_softmax_regression")
    rng = np.random.default_rng(1)
    centres = np.array([[0.0, 8.0], [-8.0, -4.0], [8.0, -4.0]])
    X = np.vstack([rng.normal(c, 0.7, size=(30, 2)) for c in centres])
    y = np.repeat(np.arange(3), 30)
    W, b, _ = m.fit(X, y, 3, lr=0.1, epochs=200)
    assert np.mean(m.predict(X, W, b) == y) == 1.0


def test_confusion_matrix(load):
    m = load("ex03_softmax_regression")
    cm = m.confusion_matrix(np.array([0, 0, 1, 2, 2]), np.array([0, 1, 1, 2, 0]), 3)
    assert cm.tolist() == [[1, 1, 0], [0, 1, 0], [1, 0, 1]]


def test_two_class_softmax_is_sigmoid_of_difference(load):
    m = load("ex03_softmax_regression")
    z = np.array([[0.3, 1.7], [-2.0, 4.0]])
    assert np.allclose(m.softmax(z)[:, 1], 1 / (1 + np.exp(-(z[:, 1] - z[:, 0]))))
