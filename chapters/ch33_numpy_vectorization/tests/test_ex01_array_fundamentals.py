import numpy as np
import pytest


def test_array_info(load):
    m = load("ex01_array_fundamentals")
    assert m.array_info(np.zeros((2, 3), dtype=np.float32)) == {
        "shape": (2, 3), "ndim": 2, "size": 6, "dtype": "float32", "nbytes": 24}
    empty = m.array_info(np.empty((0, 4)))
    assert empty["size"] == 0 and empty["nbytes"] == 0 and empty["shape"] == (0, 4)
    assert m.array_info(np.array(5))["shape"] == ()          # 0-d array


@pytest.mark.parametrize("arr, expected", [
    (np.array([100, 100, 100], dtype=np.int8), 300),       # elementwise int8 would wrap
    (np.full(1000, 255, dtype=np.uint8), 255_000),
    (np.array([-128, -128], dtype=np.int8), -256),
    (np.array([], dtype=np.int16), 0),
    (np.array([True, True, False]), 2),
    (np.array([2**62, 2**62], dtype=np.int64), 2**63),      # int64 accumulator wraps here
    (np.array([2**63, 2**63], dtype=np.uint64), 2**64),     # uint64 accumulator wraps here
    (np.array([-(2**63), -1], dtype=np.int64), -(2**63) - 1),
])
def test_safe_sum_exact(load, arr, expected):
    m = load("ex01_array_fundamentals")
    got = m.safe_sum(arr)
    assert type(got) is int and got == expected


def test_safe_sum_matches_loop_on_random(load):
    m = load("ex01_array_fundamentals")
    rng = np.random.default_rng(0)
    for dtype in (np.int8, np.uint16, np.int32, np.int64):
        info = np.iinfo(dtype)
        a = rng.integers(info.min, info.max, size=500, dtype=dtype, endpoint=True)
        assert m.safe_sum(a) == sum(int(v) for v in a)


def test_safe_sum_rejects_floats(load):
    m = load("ex01_array_fundamentals")
    with pytest.raises(TypeError):
        m.safe_sum(np.array([1.5, 2.0]))


@pytest.mark.parametrize("h, w", [(3, 4), (1, 1), (0, 5), (5, 0), (7, 3)])
def test_make_grid_all_rungs(load, h, w):
    m = load("ex01_array_fundamentals")
    g = m.make_grid(h, w)
    assert g.shape == (h, w) and g.dtype == np.int64
    assert np.array_equal(g, m.make_grid_loop(h, w))
    assert np.array_equal(g, m.make_grid_broadcast(h, w))
    if h and w:
        assert g[h - 1, w - 1] == h * w - 1
