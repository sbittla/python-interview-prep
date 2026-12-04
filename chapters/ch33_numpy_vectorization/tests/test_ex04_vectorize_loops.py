import numpy as np
import pytest


def test_examples(load):
    m = load("ex04_vectorize_loops")
    assert m.piecewise(np.array([-2.0, 1.0, 7.0])).tolist() == [4.0, 2.0, 10.0]
    assert m.count_sign_changes(np.array([1, -1, -2, 0, 3])) == 3
    assert m.running_max_drawdown(np.array([3.0, 5.0, 1.0, 4.0, 0.5])) == 4.5


def test_piecewise_boundaries(load):
    m = load("ex04_vectorize_loops")
    x = np.array([-0.0, 0.0, 4.999, 5.0, -1e-9])
    assert np.allclose(m.piecewise(x), m.piecewise_loop(x))
    assert m.piecewise(np.array([5.0]))[0] == 10.0 and m.piecewise(np.array([0.0]))[0] == 0.0
    assert m.piecewise(np.array([])).shape == (0,)
    assert m.piecewise(np.array([1, 2])).dtype == np.float64   # int input -> float output


def test_random_against_loops(load):
    m = load("ex04_vectorize_loops")
    rng = np.random.default_rng(42)
    x = rng.normal(2, 4, size=3_000)
    A, B = rng.normal(size=(300, 6)), rng.normal(size=(300, 6))
    walk = 100 + np.cumsum(rng.normal(size=2_000))
    assert np.allclose(m.piecewise(x), m.piecewise_loop(x))
    assert np.allclose(m.rowwise_dot(A, B), m.rowwise_dot_loop(A, B))
    ints = rng.integers(-2, 3, size=500)                       # many zeros
    assert m.count_sign_changes(ints) == m.count_sign_changes_loop(ints)
    assert np.isclose(m.running_max_drawdown(walk), m.running_max_drawdown_loop(walk))
    assert np.isclose(m.running_max_drawdown(walk), m.running_max_drawdown_accumulate(walk))


def test_rowwise_dot_shapes(load):
    m = load("ex04_vectorize_loops")
    assert m.rowwise_dot(np.empty((0, 3)), np.empty((0, 3))).shape == (0,)
    assert m.rowwise_dot(np.ones((4, 0)), np.ones((4, 0))).tolist() == [0.0] * 4
    out = m.rowwise_dot(np.array([[1, 2]]), np.array([[3, 4]]))
    assert out.shape == (1,) and out[0] == 11.0


@pytest.mark.parametrize("x, expected", [([], 0), ([5], 0), ([0, 0, 0], 0), ([1, 0, -1], 2)])
def test_sign_change_edges(load, x, expected):
    m = load("ex04_vectorize_loops")
    assert m.count_sign_changes(np.array(x)) == expected


@pytest.mark.parametrize("prices, expected", [([], 0.0), ([7.0], 0.0), ([1.0, 2.0, 3.0], 0.0),
                                              ([3.0, 2.0, 1.0], 2.0)])
def test_drawdown_edges(load, prices, expected):
    m = load("ex04_vectorize_loops")
    assert m.running_max_drawdown(np.array(prices)) == expected
    assert m.running_max_drawdown_accumulate(prices) == expected
