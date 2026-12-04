import numpy as np
import pytest


def test_sigmoid_extremes_without_warnings(load):
    m = load("ex02_logistic_regression")
    with np.errstate(over="raise", invalid="raise", divide="raise"):    # underflow to 0 is fine
        s = m.sigmoid(np.array([-1000.0, -30.0, 0.0, 30.0, 1000.0]))
        loss = m.bce_with_logits(np.array([1000.0, -1000.0]), np.array([0.0, 1.0]))
    assert s[0] == 0.0 and s[2] == 0.5 and s[-1] == 1.0
    assert np.isclose(s[1] + s[3], 1.0)
    assert loss == pytest.approx(1000.0)


def test_bce_at_zero_logit_is_log2(load):
    m = load("ex02_logistic_regression")
    assert m.bce_with_logits(np.zeros(4), np.array([0.0, 1.0, 1.0, 0.0])) == pytest.approx(np.log(2))


def test_gradient_matches_finite_differences(load):
    m = load("ex02_logistic_regression")
    rng = np.random.default_rng(5)
    X, y = rng.normal(size=(40, 3)), (rng.random(40) < 0.5).astype(float)
    w, b = rng.normal(size=3), -0.2
    ga, gba = m.gradients(X, y, w, b)
    gn, gbn = m.numerical_gradient(X, y, w, b)
    assert np.allclose(ga, gn, atol=1e-8) and np.isclose(gba, gbn, atol=1e-8)


def test_separable_data_high_accuracy(load):
    m = load("ex02_logistic_regression")
    rng = np.random.default_rng(0)
    X = np.vstack([rng.normal(-3, 0.5, size=(50, 2)), rng.normal(3, 0.5, size=(50, 2))])
    y = np.r_[np.zeros(50), np.ones(50)]
    w, b, losses = m.fit(X, y, lr=0.5, epochs=200)
    assert m.accuracy(y, m.predict(X, w, b)) == 1.0
    assert losses[-1] < losses[0]


def test_demo_data_generalises(load):
    m = load("ex02_logistic_regression")
    X, y = m.make_data(seed=11)
    w, b, _ = m.fit(X[:150], y[:150])
    assert m.accuracy(y[150:], m.predict(X[150:], w, b)) >= 0.8


def test_single_class_predicts_that_class(load):
    m = load("ex02_logistic_regression")
    X = np.random.default_rng(1).normal(size=(20, 2))
    w, b, _ = m.fit(X, np.zeros(20), epochs=50)
    assert m.predict(X, w, b).tolist() == [0] * 20


def test_threshold(load):
    m = load("ex02_logistic_regression")
    X = np.array([[0.0]])
    assert m.predict(X, np.array([1.0]), 0.0).tolist() == [1]          # p = 0.5 >= 0.5
    assert m.predict(X, np.array([1.0]), 0.0, threshold=0.6).tolist() == [0]
