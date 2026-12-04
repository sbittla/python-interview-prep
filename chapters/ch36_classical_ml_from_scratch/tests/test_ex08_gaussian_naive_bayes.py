import numpy as np
import pytest


def test_example(load):
    m = load("ex08_gaussian_naive_bayes")
    X, y = np.array([[0.0], [0.2], [5.0], [5.2]]), np.array([0, 0, 1, 1])
    assert m.predict(m.fit(X, y), np.array([[0.1], [4.9]])).tolist() == [0, 1]


def test_parameters(load):
    m = load("ex08_gaussian_naive_bayes")
    X = np.array([[1.0, 2.0], [3.0, 2.0], [10.0, 0.0]])
    model = m.fit(X, np.array([0, 0, 1]), var_smoothing=0.0)
    assert np.allclose(model["mean"], [[2.0, 2.0], [10.0, 0.0]])
    assert np.allclose(model["var"][0], [1.0, 0.0])                     # ddof=0, like the MLE
    assert np.allclose(np.exp(model["log_prior"]), [2 / 3, 1 / 3])


def test_probabilities_and_accuracy(load):
    m = load("ex08_gaussian_naive_bayes")
    X, y = m.make_data(seed=5)
    model = m.fit(X[:240], y[:240])
    P = m.predict_proba(model, X[240:])
    assert np.allclose(P.sum(axis=1), 1.0)
    assert np.array_equal(P.argmax(axis=1), m.predict(model, X[240:]))
    assert np.mean(m.predict(model, X[240:]) == y[240:]) >= 0.85


def test_separable_classes(load):
    m = load("ex08_gaussian_naive_bayes")
    rng = np.random.default_rng(0)
    X = np.vstack([rng.normal(-5, 1, size=(50, 4)), rng.normal(5, 1, size=(50, 4))])
    y = np.r_[np.zeros(50, int), np.ones(50, int)]
    assert np.mean(m.predict(m.fit(X, y), X) == y) == 1.0


def test_many_features_no_underflow(load):
    m = load("ex08_gaussian_naive_bayes")
    rng = np.random.default_rng(1)
    X = rng.normal(size=(20, 1000))
    y = np.r_[np.zeros(10, int), np.ones(10, int)]
    X[y == 1] += 0.5
    model = m.fit(X, y)
    jll = m.joint_log_likelihood(model, X)
    assert np.isfinite(jll).all()
    assert np.isfinite(m.predict_proba(model, X)).all()


def test_constant_features_need_smoothing(load):
    m = load("ex08_gaussian_naive_bayes")
    X = np.array([[1.0, 0.0], [1.0, 1.0], [3.0, 0.5], [4.0, 0.7]])
    model = m.fit(X, np.array([0, 0, 1, 1]), var_smoothing=1e-2)
    assert np.isfinite(m.joint_log_likelihood(model, np.array([[1.5, 0.5]]))).all()
    all_const = m.fit(np.ones((4, 2)), np.array([0, 0, 1, 1]))          # every variance is 0
    assert np.isfinite(m.joint_log_likelihood(all_const, np.ones((1, 2)))).all()


def test_zero_variance_gives_nan_that_wins_argmax(load):
    m = load("ex08_gaussian_naive_bayes")
    X = np.array([[1.0, 0.0], [1.0, 1.0], [3.0, 0.5], [4.0, 0.7]])
    y, q = np.array([0, 0, 1, 1]), np.array([[3.5, 0.6]])
    with np.errstate(divide="ignore", invalid="ignore"):
        raw = m.fit(X, y, var_smoothing=0.0)
        jll = m.joint_log_likelihood(raw, q)
        assert np.isnan(jll[0, 0]) and np.isfinite(jll[0, 1])
        assert m.predict(raw, q).tolist() == [0]                    # silently wrong
    assert m.predict(m.fit(X, y, var_smoothing=1e-2), q).tolist() == [1]


def test_single_class_and_string_labels(load):
    m = load("ex08_gaussian_naive_bayes")
    X = np.random.default_rng(2).normal(size=(6, 2))
    assert m.predict(m.fit(X, np.full(6, 7)), X).tolist() == [7] * 6
    model = m.fit(np.array([[0.0], [0.1], [9.0], [9.4]]), np.array(["ham", "ham", "spam", "spam"]))
    assert m.predict(model, np.array([[8.5]])).tolist() == ["spam"]


def test_multinomial_laplace_smoothing(load):
    m = load("ex08_gaussian_naive_bayes")
    docs = np.array([[3, 2, 2, 1, 0, 0], [2, 3, 1, 0, 1, 0], [2, 1, 3, 0, 0, 1],
                     [0, 0, 0, 3, 2, 2], [0, 0, 1, 2, 1, 3], [0, 0, 0, 2, 3, 1]])
    y = np.array([1, 1, 1, 0, 0, 0])
    q = np.array([[1, 0, 0, 3, 2, 2]])
    assert m.predict_multinomial(m.fit_multinomial(docs, y, 0.0), q).tolist() == [1]   # veto
    model = m.fit_multinomial(docs, y, 1.0)
    assert m.predict_multinomial(model, q).tolist() == [0]
    assert np.allclose(np.exp(model["log_lik"]).sum(axis=1), 1.0)
    # by hand: spam has 22 words, "free" appears 7 times; V = 6
    assert model["log_lik"][1, 0] == pytest.approx(np.log(8 / 28))
