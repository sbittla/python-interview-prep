import numpy as np
import pytest


def test_example(load):
    m = load("ex10_moving_average")
    assert m.moving_average(np.array([1.0, 2.0, 3.0, 4.0, 5.0]), 2).tolist() == [1.5, 2.5, 3.5, 4.5]


@pytest.mark.parametrize("w", [1, 2, 7, 50, 300])
def test_all_rungs_agree_on_random(load, w):
    m = load("ex10_moving_average")
    x = np.cumsum(np.random.default_rng(3).normal(size=300))
    ref = m.moving_average_loop(x, w)
    assert ref.shape == (300 - w + 1,)
    for fn in (m.moving_average, m.moving_average_convolve, m.moving_average_windows):
        assert np.allclose(fn(x, w), ref)


def test_window_bounds(load):
    m = load("ex10_moving_average")
    x = np.array([1.0, 2.0, 3.0])
    assert m.moving_average(x, 3).tolist() == [2.0]
    assert m.moving_average(x, 1).tolist() == [1.0, 2.0, 3.0]
    for bad in (0, 4, -1):
        with pytest.raises(ValueError):
            m.moving_average(x, bad)
    with pytest.raises(ValueError):
        m.moving_average(np.array([]), 1)


def test_integer_input(load):
    m = load("ex10_moving_average")
    out = m.moving_average(np.array([1, 2, 4], dtype=np.int8), 2)
    assert out.dtype == np.float64 and out.tolist() == [1.5, 3.0]


def test_ewma(load):
    m = load("ex10_moving_average")
    x = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    assert m.ewma(x, 0.5).tolist() == [1.0, 1.5, 2.25, 3.125, 4.0625]
    assert np.array_equal(m.ewma(x, 1.0), x)
    assert np.array_equal(m.ewma(x, 0.0), np.ones(5))
    assert m.ewma(np.array([]), 0.3).shape == (0,)
