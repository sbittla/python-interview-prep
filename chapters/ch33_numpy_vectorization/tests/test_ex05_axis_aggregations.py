import warnings

import numpy as np


def test_column_summary_ignores_nan(load):
    m = load("ex05_axis_aggregations")
    X = np.array([[1.0, 2.0, 3.0], [4.0, np.nan, 6.0], [7.0, 8.0, np.nan]])
    s = m.column_summary(X)
    assert np.allclose(s["mean"], [4.0, 5.0, 4.5])
    assert np.allclose(s["std"], [np.std([1, 4, 7]), 3.0, 1.5])
    assert s["min"].tolist() == [1.0, 2.0, 3.0] and s["max"].tolist() == [7.0, 8.0, 6.0]
    assert s["nan_count"].tolist() == [0, 1, 1]


def test_column_summary_all_nan_column_no_warning(load):
    m = load("ex05_axis_aggregations")
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        s = m.column_summary(np.array([[np.nan, 1.0], [np.nan, 3.0]]))
    assert np.isnan(s["mean"][0]) and np.isnan(s["max"][0]) and s["mean"][1] == 2.0
    assert s["nan_count"].tolist() == [2, 0]


def test_row_argmax_value(load):
    m = load("ex05_axis_aggregations")
    idx, vals = m.row_argmax_value(np.array([[1, 9, 3], [7, 2, 7]]))
    assert idx.tolist() == [1, 0] and vals.tolist() == [9, 7]       # tie -> first index
    rng = np.random.default_rng(5)
    X = rng.normal(size=(20, 6))
    idx, vals = m.row_argmax_value(X)
    assert np.array_equal(vals, X.max(axis=1)) and vals.shape == (20,)


def test_group_sum_all_rungs(load):
    m = load("ex05_axis_aggregations")
    assert m.group_sum(np.array([0, 2, 0]), np.array([1.0, 5.0, 3.0]), 3).tolist() == [4.0, 0.0, 5.0]
    rng = np.random.default_rng(7)
    labels = rng.integers(0, 6, size=2_000)
    values = rng.normal(size=2_000)
    fast = m.group_sum(labels, values, 8)
    assert fast.shape == (8,) and fast[6] == 0.0 and fast[7] == 0.0
    assert np.allclose(fast, m.group_sum_loop(labels, values, 8))
    assert np.allclose(fast, m.group_sum_masks(labels, values, 8))


def test_group_sum_empty_input(load):
    m = load("ex05_axis_aggregations")
    out = m.group_sum(np.array([], dtype=np.int64), np.array([]), 3)
    assert out.tolist() == [0.0, 0.0, 0.0]


def test_group_mean_empty_group_is_nan(load):
    m = load("ex05_axis_aggregations")
    with warnings.catch_warnings():
        warnings.simplefilter("error")                              # no divide warning
        out = m.group_mean(np.array([0, 0, 2]), np.array([1.0, 3.0, 10.0]), 4)
    assert out[0] == 2.0 and out[2] == 10.0
    assert np.isnan(out[1]) and np.isnan(out[3])


def test_repeated_index_trap():
    counts = np.zeros(3, dtype=int)
    counts[np.array([0, 0, 2])] += 1
    assert counts.tolist() == [1, 0, 1]
    np.add.at(counts, np.array([0, 0]), 1)
    assert counts.tolist() == [3, 0, 1]
