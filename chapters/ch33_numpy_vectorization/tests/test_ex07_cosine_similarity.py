import numpy as np


def test_example_and_zero_vector(load):
    m = load("ex07_cosine_similarity")
    S = m.cosine_similarity_matrix(np.array([[1.0, 0.0], [0.0, 0.0]]),
                                   np.array([[2.0, 0.0], [0.0, 3.0], [-1.0, 0.0]]))
    assert np.allclose(S, [[1.0, 0.0, -1.0], [0.0, 0.0, 0.0]])
    assert not np.isnan(S).any()


def test_matches_loops_on_random(load):
    m = load("ex07_cosine_similarity")
    rng = np.random.default_rng(1)
    A, B = rng.normal(size=(6, 5)), rng.normal(size=(4, 5))
    S = m.cosine_similarity_matrix(A, B)
    assert S.shape == (6, 4)
    assert np.allclose(S, m.cosine_loop(A, B))
    assert np.allclose(S, m.cosine_precomputed_norms(A, B))


def test_bounds_scale_invariance_and_self_similarity(load):
    m = load("ex07_cosine_similarity")
    rng = np.random.default_rng(2)
    A = rng.normal(size=(10, 3))
    S = m.cosine_similarity_matrix(A, A)
    assert S.max() <= 1.0 and S.min() >= -1.0
    assert np.allclose(np.diag(S), 1.0)
    assert np.allclose(m.cosine_similarity_matrix(A * 1e6, A), S)
    parallel = m.cosine_similarity_matrix(np.array([[1e-3, 1e-3]]), np.array([[7.0, 7.0]]))
    assert parallel[0, 0] <= 1.0 and np.isclose(parallel[0, 0], 1.0)


def test_top_k_similar(load):
    m = load("ex07_cosine_similarity")
    corpus = np.array([[1.0, 0.0], [0.0, 1.0], [2.0, 0.0], [1.0, 1.0]])
    idx, sc = m.top_k_similar(np.array([1.0, 0.0]), corpus, 3)
    assert idx.tolist() == [0, 2, 3]                    # tie between 0 and 2 -> lower index
    assert np.allclose(sc, [1.0, 1.0, np.sqrt(0.5)])
    idx, _ = m.top_k_similar(np.array([1.0, 0.0]), corpus, 10)
    assert idx.size == 4                                # k clipped to corpus size
    idx, sc = m.top_k_similar(np.array([1.0, 0.0]), corpus, 0)
    assert idx.size == 0 and sc.size == 0
