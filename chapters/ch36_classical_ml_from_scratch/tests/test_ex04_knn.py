import numpy as np
import pytest


def test_example(load):
    m = load("ex04_knn")
    X, y = np.array([[0.0], [1.0], [10.0]]), np.array([0, 0, 1])
    assert m.knn_predict(X, y, np.array([[0.4], [9.0]]), k=1).tolist() == [0, 1]


def test_vectorised_distances_match_loops(load):
    m = load("ex04_knn")
    rng = np.random.default_rng(0)
    A, B = rng.normal(size=(6, 4)), rng.normal(size=(9, 4))
    D = m.pairwise_sq_dists(A, B)
    assert np.allclose(D, m.pairwise_sq_dists_loops(A, B)) and D.min() >= 0
    assert np.all(m.pairwise_sq_dists(A, A).diagonal() >= 0)


@pytest.mark.parametrize("k", [1, 2, 3, 4, 7])
def test_vectorised_matches_brute_force_with_ties(load, k):
    m = load("ex04_knn")
    rng = np.random.default_rng(k)
    X = rng.integers(0, 4, size=(25, 2)).astype(float)        # many duplicates and equal distances
    y = rng.integers(0, 3, size=25)
    Q = rng.integers(0, 4, size=(15, 2)).astype(float)
    assert m.knn_predict(X, y, Q, k).tolist() == m.knn_predict_brute(X, y, Q, k).tolist()


def test_vote_and_distance_ties(load):
    m = load("ex04_knn")
    assert m.knn_predict(np.array([[0.0], [2.0]]), np.array([1, 0]), np.array([[1.0]]), 2).tolist() == [0]
    # equal distances: the lower training index wins the single neighbour slot
    assert m.knn_predict(np.array([[0.0], [2.0]]), np.array([1, 0]), np.array([[1.0]]), 1).tolist() == [1]


@pytest.mark.parametrize("k", [0, 4])
def test_invalid_k_raises(load, k):
    m = load("ex04_knn")
    with pytest.raises(ValueError):
        m.knn_predict(np.zeros((3, 1)), np.array([0, 1, 1]), np.zeros((1, 1)), k)
    with pytest.raises(ValueError):
        m.knn_predict_brute(np.zeros((3, 1)), np.array([0, 1, 1]), np.zeros((1, 1)), k)


def test_k_equals_n_predicts_majority(load):
    m = load("ex04_knn")
    X = np.arange(5.0)[:, None]
    assert m.knn_predict(X, np.array([2, 2, 1, 2, 1]), np.array([[100.0], [-5.0]]), 5).tolist() == [2, 2]


def test_single_class_and_duplicate_points(load):
    m = load("ex04_knn")
    X = np.zeros((4, 2))
    assert m.knn_predict(X, np.full(4, 3), np.array([[1.0, 1.0]]), 3).tolist() == [3]


def test_separable_blobs_and_choose_k(load):
    m = load("ex04_knn")
    rng = np.random.default_rng(3)
    X = np.vstack([rng.normal(-3, 0.6, size=(60, 2)), rng.normal(3, 0.6, size=(60, 2))])
    y = np.r_[np.zeros(60, int), np.ones(60, int)]
    perm = rng.permutation(120)
    X, y = X[perm], y[perm]
    assert np.mean(m.knn_predict(X[:80], y[:80], X[80:], 5) == y[80:]) == 1.0
    best, scores = m.choose_k(X[:80], y[:80], X[80:], y[80:], [1, 3, 5])
    assert best == 1 and set(scores) == {1, 3, 5}      # all perfect -> smallest k
