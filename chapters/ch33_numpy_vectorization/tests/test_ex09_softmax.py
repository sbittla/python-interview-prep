import numpy as np
import pytest


def softmax_loop(row):
    m = max(row)
    e = [np.exp(v - m) for v in row]
    s = sum(e)
    return [v / s for v in e]


def test_examples(load):
    m = load("ex09_softmax")
    assert m.softmax(np.array([1.0, 2.0, 3.0])).round(4).tolist() == [0.09, 0.2447, 0.6652]
    assert m.softmax(np.array([1000.0, 1000.0])).tolist() == [0.5, 0.5]


def test_huge_and_tiny_logits_are_stable(load):
    m = load("ex09_softmax")
    for z in ([1000.0, 1001.0, 1002.0], [-1000.0, -1001.0, -1002.0], [1e308, 0.0]):
        p = m.softmax(np.array(z))
        assert np.all(np.isfinite(p)) and np.isclose(p.sum(), 1.0)
    with np.errstate(over="ignore", invalid="ignore"):
        assert np.isnan(m.naive_softmax(np.array([1000.0, 1001.0]))).all()


def test_shift_invariance_and_loop_reference(load):
    m = load("ex09_softmax")
    rng = np.random.default_rng(9)
    Z = rng.normal(0, 5, size=(8, 6))
    P = m.softmax(Z, axis=1)
    assert np.allclose(P, m.softmax(Z + 123.0, axis=1))
    assert np.allclose(P, [softmax_loop(r) for r in Z])
    assert np.allclose(P.sum(axis=1), 1.0)


def test_axis_handling_and_shapes(load):
    m = load("ex09_softmax")
    rng = np.random.default_rng(10)
    Z = rng.normal(size=(3, 4, 5))
    for axis in (0, 1, 2, -1):
        P = m.softmax(Z, axis=axis)
        assert P.shape == Z.shape
        assert np.allclose(P.sum(axis=axis), 1.0)
    col = Z[:, 0, :1]                                   # shape (3, 1)
    assert np.array_equal(m.softmax(col, axis=-1), np.ones((3, 1)))   # one entry per row
    assert np.allclose(m.softmax(col, axis=0).sum(), 1.0)


def test_per_row_max_needed_for_batches(load):
    m = load("ex09_softmax")
    batch = np.array([[1000.0, 1001.0], [1.0, 2.0]])
    with np.errstate(invalid="ignore"):
        assert np.isnan(m.global_max_softmax(batch)[1]).all()
    assert np.allclose(m.softmax(batch, axis=1)[0], m.softmax(batch, axis=1)[1])


def test_masking_and_temperature(load):
    m = load("ex09_softmax")
    assert m.softmax(np.array([0.0, -np.inf, 0.0])).tolist() == [0.5, 0.0, 0.5]
    z = np.array([2.0, 1.0, 0.1])
    cold, hot = m.softmax(z, temperature=0.01), m.softmax(z, temperature=1e6)
    assert np.allclose(cold, [1.0, 0.0, 0.0]) and np.allclose(hot, 1 / 3, atol=1e-5)
    with pytest.raises(ValueError):
        m.softmax(z, temperature=0.0)
    assert m.softmax(np.array([1, 2, 3])).dtype == np.float64   # int logits accepted
