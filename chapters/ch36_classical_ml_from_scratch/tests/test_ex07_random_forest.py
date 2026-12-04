import numpy as np
import pytest


def test_bootstrap(load):
    m = load("ex07_random_forest")
    rng = np.random.default_rng(0)
    idx = m.bootstrap_indices(1000, rng)
    assert len(idx) == 1000 and idx.min() >= 0 and idx.max() < 1000
    fracs = [len(np.unique(m.bootstrap_indices(2000, rng))) / 2000 for _ in range(10)]
    assert np.mean(fracs) == pytest.approx(1 - np.exp(-1), abs=0.01)


def test_forest_beats_single_deep_tree_on_demo(load):
    m = load("ex07_random_forest")
    X, y = m.make_data()
    single = m.fit_tree(X[:400], y[:400], 12, 5, np.random.default_rng(0))
    rf = m.fit_forest(X[:400], y[:400], n_trees=25, max_depth=12, max_features=2, seed=0)
    acc_single = np.mean(m.predict_tree(single, X[400:]) == y[400:])
    acc_rf = np.mean(m.predict_forest(rf, X[400:]) == y[400:])
    assert acc_rf > acc_single + 0.05


def test_multiclass_separable(load):
    m = load("ex07_random_forest")
    rng = np.random.default_rng(2)
    centres = np.array([[0.0, 0.0, 0.0], [6.0, 0.0, 0.0], [0.0, 6.0, 0.0]])
    X = np.vstack([rng.normal(c, 0.7, size=(40, 3)) for c in centres])
    y = np.repeat(np.arange(3), 40)
    perm = rng.permutation(120)
    X, y = X[perm], y[perm]
    rf = m.fit_forest(X[:90], y[:90], n_trees=15, max_depth=5, max_features=2, seed=1)
    assert np.mean(m.predict_forest(rf, X[90:]) == y[90:]) >= 0.95
    assert m.oob_accuracy(rf, X[:90], y[:90]) >= 0.9


def test_single_class(load):
    m = load("ex07_random_forest")
    X = np.random.default_rng(0).normal(size=(20, 3))
    rf = m.fit_forest(X, np.full(20, 2), n_trees=5, max_features=2)
    assert m.predict_forest(rf, X).tolist() == [2] * 20


def test_vote_tie_goes_to_smallest_label(load):
    m = load("ex07_random_forest")
    leaf = lambda v: {"leaf": True, "value": v}
    forest = [(leaf(1), None), (leaf(0), None), (leaf(2), None), (leaf(2), None), (leaf(1), None)]
    assert m.predict_forest(forest, np.zeros((1, 1))).tolist() == [1]


def test_invalid_max_features(load):
    m = load("ex07_random_forest")
    with pytest.raises(ValueError):
        m.fit_forest(np.zeros((5, 2)), np.zeros(5, int), max_features=3)


def test_seeded_forest_is_deterministic(load):
    m = load("ex07_random_forest")
    X, y = m.make_data(n=200, seed=3)
    a = m.predict_forest(m.fit_forest(X, y, n_trees=5, seed=9), X)
    b = m.predict_forest(m.fit_forest(X, y, n_trees=5, seed=9), X)
    assert np.array_equal(a, b)
