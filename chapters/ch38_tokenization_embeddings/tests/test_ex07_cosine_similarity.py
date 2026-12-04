import warnings

import numpy as np
import pytest


def test_cosine_basic(load):
    m = load("ex07_cosine_similarity")
    assert m.cosine(np.array([1.0, 0.0]), np.array([1.0, 1.0])) == pytest.approx(2 ** -0.5)
    assert m.cosine(np.array([1.0, 2.0]), np.array([-1.0, -2.0])) == pytest.approx(-1.0)
    assert m.cosine(np.array([3, 4]), np.array([3, 4])) == pytest.approx(1.0)   # ints


@pytest.mark.parametrize("a, b", [([0.0, 0.0], [1.0, 1.0]), ([1.0, 1.0], [0.0, 0.0]),
                                  ([0.0, 0.0], [0.0, 0.0])])
def test_cosine_zero_vectors(load, a, b):
    m = load("ex07_cosine_similarity")
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert m.cosine(np.array(a), np.array(b)) == 0.0


def test_normalize_and_pairwise_zero_rows(load):
    m = load("ex07_cosine_similarity")
    rng = np.random.default_rng(38)
    A, B = rng.normal(size=(6, 5)), rng.normal(size=(4, 5))
    A[2] = 0.0; B[1] = 0.0
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        N = m.l2_normalize(A)
        P = m.pairwise_cosine(A, B)
    assert np.all(N[2] == 0) and np.allclose(np.linalg.norm(np.delete(N, 2, 0), axis=1), 1)
    assert P.shape == (6, 4) and np.all(P[2] == 0) and np.all(P[:, 1] == 0)
    assert np.allclose(P, m.pairwise_cosine_loops(A, B))
    assert np.all(np.abs(P) <= 1 + 1e-12)
    assert np.all(m.l2_normalize(np.array([[1e-20, 0.0]])) == 0)


def test_scale_invariance_and_dot_disagreement(load):
    m = load("ex07_cosine_similarity")
    q = np.array([1.0, 1.0])
    D = np.array([[1.0, 1.0], [5.0, 0.5]])
    assert np.argmax(D @ q) == 1                                # dot prefers the long vector
    assert np.argmax(m.pairwise_cosine(D, q[None])[:, 0]) == 0  # cosine prefers the aligned one
    assert m.cosine(7 * q, D[1]) == pytest.approx(m.cosine(q, D[1]))


def test_euclid_identity(load):
    m = load("ex07_cosine_similarity")
    rng = np.random.default_rng(1)
    A, B = m.l2_normalize(rng.normal(size=(5, 8))), m.l2_normalize(rng.normal(size=(3, 8)))
    direct = np.linalg.norm(A[:, None] - B[None], axis=-1)
    assert np.allclose(direct, m.euclid_from_cosine(A @ B.T))
    assert m.euclid_from_cosine(np.array([1.0 + 1e-15]))[0] == 0.0   # clipped, not NaN
