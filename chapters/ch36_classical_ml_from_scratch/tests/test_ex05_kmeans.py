import numpy as np
import pytest


def test_example(load):
    m = load("ex05_kmeans")
    X = np.array([[0.0, 0.0], [0.0, 1.0], [10.0, 0.0], [10.0, 1.0]])
    _, labels, inertia, _ = m.kmeans(X, 2, init="k-means++", seed=0)
    assert inertia == pytest.approx(1.0)
    assert labels[0] == labels[1] != labels[2] == labels[3]


@pytest.mark.parametrize("init", ["k-means++", "random"])
def test_recovers_separated_blobs(load, init):
    m = load("ex05_kmeans")
    rng = np.random.default_rng(0)
    centres = np.array([[0.0, 0.0], [20.0, 0.0], [0.0, 20.0]])
    X = np.vstack([rng.normal(c, 0.5, size=(40, 2)) for c in centres])
    best = min((m.kmeans(X, 3, init=init, seed=s) for s in range(5)), key=lambda r: r[2])
    key = lambda A: np.lexsort((np.round(A[:, 1], -1), np.round(A[:, 0], -1)))   # sort by blob
    assert np.allclose(best[0][key(best[0])], centres[key(centres)], atol=0.3)


def test_k1_is_mean_and_kn_is_zero(load):
    m = load("ex05_kmeans")
    X = np.random.default_rng(1).normal(size=(12, 3))
    C, _, inertia, _ = m.kmeans(X, 1)
    assert np.allclose(C[0], X.mean(axis=0))
    assert inertia == pytest.approx(((X - X.mean(axis=0)) ** 2).sum())
    assert m.kmeans(X, 12, seed=0)[2] == pytest.approx(0.0)


@pytest.mark.parametrize("k", [0, 5])
def test_invalid_k(load, k):
    m = load("ex05_kmeans")
    with pytest.raises(ValueError):
        m.kmeans(np.zeros((4, 2)), k)


@pytest.mark.parametrize("init", ["k-means++", "random"])
def test_duplicates_fewer_distinct_points_than_k(load, init):
    m = load("ex05_kmeans")
    X = np.array([[0.0, 0.0]] * 3 + [[1.0, 1.0]])
    with np.errstate(all="raise"):
        C, labels, inertia, _ = m.kmeans(X, 3, init=init, seed=0)
    assert inertia == 0.0 and np.isfinite(C).all()


def test_empty_clusters_reseeded_at_distinct_points(load):
    m = load("ex05_kmeans")
    X = np.array([[0.0], [1.0], [2.0], [10.0], [11.0], [12.0]])
    C, labels, inertia, _ = m.kmeans(X, 3, init=np.array([[1.0], [100.0], [200.0]]))
    assert len(np.unique(C[:, 0])) == 3
    assert len(np.unique(labels)) == 3
    assert inertia == pytest.approx(2.5)


def test_bad_init_shape(load):
    m = load("ex05_kmeans")
    with pytest.raises(ValueError):
        m.kmeans(np.zeros((5, 2)), 2, init=np.zeros((3, 2)))


def test_kmeanspp_lower_mean_inertia_on_demo(load):
    m = load("ex05_kmeans")
    X = m.make_data()
    rand = np.mean([m.kmeans(X, 9, init="random", seed=s)[2] for s in range(10)])
    pp = np.mean([m.kmeans(X, 9, init="k-means++", seed=s)[2] for s in range(10)])
    assert pp < rand


def test_seeded_runs_are_deterministic(load):
    m = load("ex05_kmeans")
    X = m.make_data(seed=4)
    a, b = m.kmeans(X, 5, seed=7), m.kmeans(X, 5, seed=7)
    assert np.array_equal(a[0], b[0]) and a[2] == b[2]
