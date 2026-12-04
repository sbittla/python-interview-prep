import numpy as np
import pytest


def test_example(load):
    m = load("ex09_pca_svd")
    X = np.array([[1.0, 1.0], [2.0, 2.0], [3.0, 3.0]])
    assert np.round(m.pca_svd(X, 1)["components"], 4).tolist() == [[0.7071, 0.7071]]


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_svd_eig_and_power_iteration_agree(load, seed):
    m = load("ex09_pca_svd")
    X = m.make_data(seed=seed)
    a, b = m.pca_svd(X, 3), m.pca_eig(X, 3)
    assert np.allclose(a["components"], b["components"], atol=1e-8)
    assert np.allclose(a["explained_variance"], b["explained_variance"])
    assert np.allclose(m.top_k_power(X, 2, iters=200, seed=seed), a["components"][:2], atol=1e-6)


def test_variances_and_orthonormality(load):
    m = load("ex09_pca_svd")
    X = m.make_data(seed=3)
    model = m.pca_svd(X, 5)
    assert np.allclose(model["components"] @ model["components"].T, np.eye(5))
    assert model["explained_variance_ratio"].sum() == pytest.approx(1.0)
    Z = m.transform(model, X)
    assert np.allclose(Z.mean(axis=0), 0.0)
    assert np.allclose(Z.var(axis=0, ddof=1), model["explained_variance"])
    assert np.all(np.diff(model["explained_variance"]) <= 1e-12)
    assert np.allclose(m.inverse_transform(model, Z), X)                  # full rank: exact


def test_reconstruction_error_decreases_with_k(load):
    m = load("ex09_pca_svd")
    X = m.make_data(seed=4)
    errs = []
    for k in range(1, 6):
        model = m.pca_svd(X, k)
        errs.append(np.mean((X - m.inverse_transform(model, m.transform(model, X))) ** 2))
    assert all(a > b for a, b in zip(errs, errs[1:]))
    assert m.choose_k(m.pca_svd(X, 5)["explained_variance_ratio"], 0.99) == 2


def test_choose_k(load):
    m = load("ex09_pca_svd")
    r = np.array([0.5, 0.3, 0.15, 0.05])
    assert [m.choose_k(r, t) for t in (0.4, 0.5, 0.8, 0.81, 1.0)] == [1, 1, 2, 3, 4]


def test_ill_conditioned_small_variance(load):
    m = load("ex09_pca_svd")
    rng = np.random.default_rng(1)
    Z = rng.normal(size=(500, 2)) * np.array([1.0, 1e-9])
    X = Z @ np.linalg.qr(rng.normal(size=(2, 2)))[0].T
    true_small = Z[:, 1].var(ddof=1)
    assert m.pca_svd(X, 2)["explained_variance"][1] == pytest.approx(true_small, rel=0.05)


@pytest.mark.parametrize("shape, k", [((3, 5), 4), ((10, 2), 3), ((10, 2), 0), ((1, 3), 1)])
def test_invalid_inputs(load, shape, k):
    m = load("ex09_pca_svd")
    with pytest.raises(ValueError):
        m.pca_svd(np.random.default_rng(0).normal(size=shape), k)


def test_constant_and_duplicate_points(load):
    m = load("ex09_pca_svd")
    assert m.pca_svd(np.ones((4, 3)), 2)["explained_variance_ratio"].tolist() == [0.0, 0.0]
    X = np.array([[1.0, 2.0]] * 3 + [[3.0, 6.0]] * 3)                  # rank 1, duplicates
    model = m.pca_svd(X, 2)
    assert model["explained_variance_ratio"][0] == pytest.approx(1.0)
    assert np.allclose(np.abs(model["components"][0]), np.array([1.0, 2.0]) / np.sqrt(5))


def test_mean_is_from_training_data(load):
    m = load("ex09_pca_svd")
    X = m.make_data(seed=5)
    model = m.pca_svd(X[:100], 2)
    assert np.allclose(model["mean"], X[:100].mean(axis=0))
    assert m.transform(model, X[100:]).shape == (100, 2)
