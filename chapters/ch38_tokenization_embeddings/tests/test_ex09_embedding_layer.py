import numpy as np
import pytest


def test_seeded_init_and_padding(load):
    m = load("ex09_embedding_layer")
    a, b = m.Embedding(10, 4, seed=3), m.Embedding(10, 4, seed=3)
    assert np.array_equal(a.W, b.W)
    assert np.array_equal(a.W, np.random.default_rng(3).standard_normal((10, 4)))
    p = m.Embedding(10, 4, padding_idx=2, seed=3)
    assert np.all(p.W[2] == 0) and np.array_equal(p.W[3], a.W[3])
    with pytest.raises(ValueError):
        m.Embedding(10, 4, padding_idx=10)


@pytest.mark.parametrize("ids", [np.array(3), np.array([1, 2, 2]), np.array([[0, 9], [4, 4]]),
                                 np.zeros((0,), int)])
def test_forward_shapes_match_onehot(load, ids):
    m = load("ex09_embedding_layer")
    e = m.Embedding(10, 4, seed=1)
    out = e.forward(ids)
    assert out.shape == ids.shape + (4,)
    assert np.allclose(out, m.onehot_forward(ids, e.W))


@pytest.mark.parametrize("bad", [[-1], [10], [1.0], [[0, 11]]])
def test_forward_rejects_bad_ids(load, bad):
    m = load("ex09_embedding_layer")
    with pytest.raises(ValueError):
        m.Embedding(10, 4).forward(np.array(bad))


def test_backward_scatter_add_repeated_ids(load):
    m = load("ex09_embedding_layer")
    e = m.Embedding(5, 3, seed=0)
    ids = np.array([[1, 1, 4], [1, 0, 4]])
    G = np.random.default_rng(2).standard_normal((2, 3, 3))
    dW = e.backward(ids, G)
    assert np.allclose(dW[1], G[0, 0] + G[0, 1] + G[1, 0])
    assert np.allclose(dW, m.onehot_backward(ids, G, 5))
    assert np.all(dW[[2, 3]] == 0)
    assert not np.allclose(m.backward_wrong(ids, G, 5), dW)   # the buffered += bug
    assert np.all(e.backward(np.zeros((0,), int), np.zeros((0, 3))) == 0)


def test_backward_finite_difference(load):
    m = load("ex09_embedding_layer")
    e = m.Embedding(6, 4, seed=7)
    ids = np.array([[2, 5, 2, 2]])
    G = np.random.default_rng(1).standard_normal((1, 4, 4))
    dW = e.backward(ids, G)
    eps = 1e-6
    for r, c in [(2, 0), (5, 3), (0, 1)]:
        Wp, Wm = e.W.copy(), e.W.copy()
        Wp[r, c] += eps; Wm[r, c] -= eps
        num = ((Wp[ids] * G).sum() - (Wm[ids] * G).sum()) / (2 * eps)
        assert num == pytest.approx(dW[r, c], abs=1e-6)


def test_padding_row_frozen_and_sparse_update(load):
    m = load("ex09_embedding_layer")
    e = m.Embedding(8, 3, padding_idx=0, seed=0)
    ids = np.array([[3, 0, 0], [6, 3, 0]])
    before = e.W.copy()
    e.sgd_step(e.backward(ids, np.ones((2, 3, 3))), lr=0.5)
    changed = np.flatnonzero(np.any(e.W != before, axis=1)).tolist()
    assert changed == [3, 6] and np.all(e.W[0] == 0)


def test_mean_pool(load):
    m = load("ex09_embedding_layer")
    H = np.arange(24, dtype=float).reshape(2, 3, 4)
    mask = np.array([[True, True, False], [False, False, False]])
    out = m.mean_pool(H, mask)
    assert np.allclose(out[0], H[0, :2].mean(0)) and np.all(out[1] == 0)
    assert not np.isnan(out).any()
