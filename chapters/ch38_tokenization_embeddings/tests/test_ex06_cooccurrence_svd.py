import numpy as np
import pytest


def test_vocab_and_cooccurrence(load):
    m = load("ex06_cooccurrence_svd")
    s = ["a b c", "a c"]
    v = m.build_vocab(s)
    assert v == {"a": 0, "b": 1, "c": 2}
    C = m.cooccurrence(s, v, window=2)
    assert np.allclose(C, C.T)
    assert C[0, 1] == 1.0 and C[1, 2] == 1.0
    assert C[0, 2] == pytest.approx(0.5 + 1.0)               # distance 2 in s1, 1 in s2
    assert np.all(np.diag(C) == 0)
    assert m.build_vocab(s, min_count=2) == {"a": 0, "c": 1}


def test_ppmi_properties(load):
    m = load("ex06_cooccurrence_svd")
    C = np.array([[0, 4, 0], [4, 0, 1], [0, 1, 0]], float)
    P = m.ppmi(C)
    assert np.all(P >= 0) and np.isfinite(P).all()
    assert np.all(P[C == 0] == 0)
    assert np.all(m.ppmi(np.zeros((3, 3))) == 0)
    Cz = np.array([[0, 2, 0], [2, 0, 0], [0, 0, 0]], float)   # word 2 never co-occurs
    assert np.isfinite(m.ppmi(Cz)).all()


def test_svd_deterministic_unit_rows(load):
    m = load("ex06_cooccurrence_svd")
    rng = np.random.default_rng(0)
    A = rng.random((10, 10)); M = A + A.T
    E1, E2 = m.svd_embeddings(M, 4), m.svd_embeddings(M.copy(), 4)
    assert np.array_equal(E1, E2)
    assert np.allclose(np.linalg.norm(E1, axis=1), 1)
    for j in range(4):                                        # sign convention
        col = E1[:, j]
        assert col[np.argmax(np.abs(col))] > 0


def test_corpus_neighbours(load):
    m = load("ex06_cooccurrence_svd")
    sents = m.DATA.read_text(encoding="utf-8").splitlines()
    v = m.build_vocab(sents, 2)
    E = m.svd_embeddings(m.ppmi(m.cooccurrence(sents, v, 2)), 12)
    nn = m.nearest(E, v, "bread", 4)
    assert len(nn) == 4 and "bread" not in [w for w, _ in nn]
    assert {w for w, _ in nn} >= {"cheese", "rice"}
    assert [s for _, s in nn] == sorted([s for _, s in nn], reverse=True)
