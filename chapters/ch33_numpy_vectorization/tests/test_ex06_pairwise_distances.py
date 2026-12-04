import numpy as np
import pytest


def test_example(load):
    m = load("ex06_pairwise_distances")
    out = m.pairwise_gram(np.array([[0.0, 0.0]]), np.array([[3.0, 4.0], [0.0, 1.0]]))
    assert out.tolist() == [[5.0, 1.0]]


@pytest.mark.parametrize("seed, mm, n, d", [(0, 4, 5, 3), (1, 1, 7, 2), (2, 9, 1, 16), (3, 6, 6, 1)])
def test_three_rungs_agree(load, seed, mm, n, d):
    m = load("ex06_pairwise_distances")
    rng = np.random.default_rng(seed)
    A, B = rng.normal(size=(mm, d)), rng.normal(size=(n, d))
    ref = m.pairwise_loop(A, B)
    assert ref.shape == (mm, n)
    assert np.allclose(m.pairwise_broadcast(A, B), ref)
    assert np.allclose(m.pairwise_gram(A, B), ref)


def test_integer_input_and_empty(load):
    m = load("ex06_pairwise_distances")
    A = np.array([[0, 0], [1, 1]])
    assert np.allclose(m.pairwise_gram(A, A), [[0, np.sqrt(2)], [np.sqrt(2), 0]])
    assert m.pairwise_gram(np.empty((0, 3)), np.ones((4, 3))).shape == (0, 4)
    assert m.pairwise_broadcast(np.ones((2, 3)), np.empty((0, 3))).shape == (2, 0)


def test_non_negative_and_exact_zero_diagonal(load):
    m = load("ex06_pairwise_distances")
    rng = np.random.default_rng(9)
    far = rng.normal(size=(20, 3)) + 1e6                   # cancellation-prone
    D = m.self_distances(far)
    assert np.all(D >= 0) and np.all(np.isfinite(D))
    assert np.array_equal(np.diag(D), np.zeros(20))
    assert np.allclose(D, D.T)


def test_gram_loses_precision_far_from_origin(load):
    m = load("ex06_pairwise_distances")
    rng = np.random.default_rng(0)
    far = rng.normal(size=(5, 2)) + 1e8
    exact = m.pairwise_broadcast(far, far)
    assert not np.allclose(m.pairwise_gram(far, far), exact)        # the documented weakness
    c = far - far.mean(axis=0)                                       # distances are translation-invariant
    assert np.allclose(m.pairwise_gram(c, c), exact)


def test_nearest_neighbor(load):
    m = load("ex06_pairwise_distances")
    q = np.array([[0.0, 0.0], [5.0, 5.0], [-3.0, 1.0]])
    p = np.array([[1.0, 1.0], [4.0, 4.0], [-2.0, 0.0], [10.0, 10.0]])
    assert m.nearest_neighbor(q, p).tolist() == [0, 1, 2]
    tie = m.nearest_neighbor(np.array([[0.0, 0.0]]), np.array([[1.0, 0.0], [-1.0, 0.0]]))
    assert tie.tolist() == [0]
    with pytest.raises(ValueError):
        m.nearest_neighbor(q, np.empty((0, 2)))


def test_duplicates_and_gram_diagonal(load):
    m = load("ex06_pairwise_distances")
    rng = np.random.default_rng(0)
    A = rng.normal(size=(50, 8)) * 3 + 5
    B = np.vstack([A[3], A[3], A[7]])                      # duplicate rows in B
    assert m.pairwise_broadcast(A, B)[3, 0] == 0.0
    assert m.nearest_neighbor(A[[3, 7]], B).tolist() == [0, 2]   # tie -> lower index
    assert np.diag(m.pairwise_gram(A, A)).max() > 0          # Gram diagonal is not exact
    assert np.array_equal(np.diag(m.self_distances(A)), np.zeros(50))
