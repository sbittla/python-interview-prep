import numpy as np
import pytest


def test_to_batches_example(load):
    m = load("ex13_reshape_stack")
    X = np.arange(10).reshape(5, 2)
    B, mask = m.to_batches(X, 2, pad_value=-1)
    assert B.shape == (3, 2, 2) and mask.shape == (3, 2)
    assert B[2, 1].tolist() == [-1, -1] and mask.sum() == 5
    assert np.array_equal(B[mask], X)


@pytest.mark.parametrize("n, bs, num", [(4, 2, 2), (5, 5, 1), (1, 3, 1), (0, 4, 0), (7, 1, 7)])
def test_to_batches_shapes(load, n, bs, num):
    m = load("ex13_reshape_stack")
    X = np.random.default_rng(n).normal(size=(n, 3))
    B, mask = m.to_batches(X, bs)
    assert B.shape == (num, bs, 3) and mask.shape == (num, bs)
    assert np.array_equal(B[mask], X)


def test_to_batches_1d_and_bad_size(load):
    m = load("ex13_reshape_stack")
    B, mask = m.to_batches(np.arange(5), 2)
    assert B.shape == (3, 2) and B[2].tolist() == [4, 0]
    with pytest.raises(ValueError):
        m.to_batches(np.arange(5), 0)


def test_patchify_example(load):
    m = load("ex13_reshape_stack")
    P = m.patchify(np.arange(16).reshape(4, 4, 1), 2)
    assert P.tolist() == [[0, 1, 4, 5], [2, 3, 6, 7], [8, 9, 12, 13], [10, 11, 14, 15]]


@pytest.mark.parametrize("H, W, C, p", [(32, 48, 3, 8), (4, 4, 1, 4), (6, 9, 2, 3), (5, 5, 3, 1)])
def test_patchify_rungs_and_round_trip(load, H, W, C, p):
    m = load("ex13_reshape_stack")
    img = np.random.default_rng(H * W).integers(0, 255, size=(H, W, C))
    P = m.patchify(img, p)
    assert P.shape == (H * W // (p * p), p * p * C)
    assert np.array_equal(P, m.patchify_loop(img, p))
    assert np.array_equal(P, m.patchify_rows(img, p))
    assert np.array_equal(m.unpatchify(P, H, W, C, p), img)


def test_patchify_errors(load):
    m = load("ex13_reshape_stack")
    with pytest.raises(ValueError):
        m.patchify(np.zeros((6, 8, 3)), 4)
    with pytest.raises(ValueError):
        m.unpatchify(np.zeros((5, 12)), 4, 4, 3, 2)


def test_transpose_reshape_order():
    m2 = np.arange(6).reshape(2, 3)
    assert m2.T.reshape(-1).tolist() == [0, 3, 1, 4, 2, 5]
    assert np.shares_memory(m2, m2.T) and not m2.T.flags["C_CONTIGUOUS"]
    assert not np.shares_memory(m2, m2.T.reshape(-1))   # non-contiguous reshape copies
