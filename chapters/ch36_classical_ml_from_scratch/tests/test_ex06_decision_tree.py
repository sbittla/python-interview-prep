import numpy as np
import pytest


def test_impurities(load):
    m = load("ex06_decision_tree")
    assert m.entropy(np.array([0, 0, 1, 1])) == pytest.approx(1.0)
    assert m.gini(np.array([0, 0, 1, 1])) == pytest.approx(0.5)
    assert m.entropy(np.array([0, 0, 0, 1])) == pytest.approx(0.811278, abs=1e-6)
    assert m.entropy(np.array([2, 2])) == 0.0 and m.gini(np.array([2, 2])) == 0.0
    assert m.entropy(np.array([0, 1, 2, 3])) == pytest.approx(2.0)


def test_information_gain_perfect_split(load):
    m = load("ex06_decision_tree")
    y = np.array([0, 0, 1, 1])
    assert m.information_gain(y, np.array([True, True, False, False])) == pytest.approx(1.0)
    assert m.information_gain(y, np.array([True, False, True, False])) == pytest.approx(0.0)


@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize("criterion", ["entropy", "gini"])
def test_sorted_sweep_matches_brute_force(load, seed, criterion):
    m = load("ex06_decision_tree")
    rng = np.random.default_rng(seed)
    X = rng.integers(0, 6, size=(40, 3)).astype(float)       # repeated values -> invalid split points
    y = rng.integers(0, 3, size=40)
    fast, slow = m.best_split(X, y, criterion), m.best_split_brute(X, y, criterion)
    assert (fast is None) == (slow is None)
    if fast:
        assert fast[0] == slow[0] and fast[1] == pytest.approx(slow[1]) and fast[2] == pytest.approx(slow[2])


def test_pure_node_is_leaf(load):
    m = load("ex06_decision_tree")
    tree = m.build_tree(np.random.default_rng(0).normal(size=(10, 2)), np.ones(10, int), max_depth=5)
    assert tree["leaf"] and tree["value"] == 1


def test_duplicate_points_with_conflicting_labels(load):
    m = load("ex06_decision_tree")
    X, y = np.ones((6, 2)), np.array([0, 1, 1, 0, 1, 1])
    assert m.best_split(X, y) is None
    tree = m.build_tree(X, y, max_depth=5)
    assert tree["leaf"] and tree["value"] == 1 and tree["counts"] == [2, 4]


def test_single_sample_and_threshold_tie(load):
    m = load("ex06_decision_tree")
    assert m.best_split(np.array([[3.0]]), np.array([1])) is None
    assert m.best_split_brute(np.array([[3.0]]), np.array([1])) is None
    assert m.build_tree(np.array([[3.0]]), np.array([1]), min_samples_split=1)["leaf"]
    t = m.build_tree(np.array([[1.0], [2.0], [3.0], [4.0]]), np.array([0, 0, 1, 1]))
    assert m.predict(t, np.array([[t["threshold"]]])).tolist() == [0]   # x == threshold goes left


def test_max_depth_zero_and_min_samples(load):
    m = load("ex06_decision_tree")
    X, y = np.arange(6.0)[:, None], np.array([0, 0, 0, 1, 1, 1])
    assert m.build_tree(X, y, max_depth=0)["leaf"]
    assert m.build_tree(X, y, max_depth=3, min_samples_split=7)["leaf"]
    t = m.build_tree(X, y, max_depth=3)
    assert t["feature"] == 0 and t["threshold"] == pytest.approx(2.5)


def test_fits_axis_aligned_rule_exactly(load):
    m = load("ex06_decision_tree")
    rng = np.random.default_rng(1)
    X = rng.uniform(0, 10, size=(200, 2))
    y = ((X[:, 0] > 5) & (X[:, 1] > 3)).astype(int)
    tree = m.build_tree(X[:150], y[:150], max_depth=3, criterion="gini")
    assert np.mean(m.predict(tree, X[:150]) == y[:150]) == 1.0
    assert np.mean(m.predict(tree, X[150:]) == y[150:]) >= 0.95


def test_deep_tree_memorises_noise(load):
    m = load("ex06_decision_tree")
    X, y = m.make_data()
    tree = m.build_tree(X[:200], y[:200], max_depth=20)
    assert np.mean(m.predict(tree, X[:200]) == y[:200]) == 1.0
    lines = m.tree_to_lines(tree, ["x0", "x1"])
    assert lines[0].startswith("if x0 <=")
