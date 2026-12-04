import numpy as np
import pytest


def test_clip_outliers_example_and_no_mutation(load):
    m = load("ex02_indexing_masks")
    x = np.array([1.0, 2.0, 3.0, 100.0])
    out = m.clip_outliers(x, 1.0)
    assert out.tolist() == [1.0, 2.0, 3.0, 2.5]
    assert x.tolist() == [1.0, 2.0, 3.0, 100.0]            # input untouched
    assert not np.shares_memory(out, x)


def test_clip_outliers_edge_cases(load):
    m = load("ex02_indexing_masks")
    assert m.clip_outliers(np.array([]), 2.0).size == 0
    const = np.full(5, 3.0)                                 # sd = 0: nothing is an outlier
    assert np.array_equal(m.clip_outliers(const, 1.0), const)
    ints = m.clip_outliers(np.array([1, 2, 3, 100]), 1.0)   # ints in, floats out
    assert ints.dtype == np.float64 and ints[-1] == 2.5


@pytest.mark.parametrize("x, k, expected", [
    ([5, 1, 9, 9, 3], 2, [2, 3]),
    ([5, 1, 9, 9, 3], 1, [2]),                              # tie: lower index wins
    ([4, 4, 4, 4], 2, [0, 1]),
    ([1, 2, 3], 0, []),
    ([1, 2, 3], 3, [2, 1, 0]),
    ([-1.5, -0.5, -2.0], 2, [1, 0]),
])
def test_top_k_examples(load, x, k, expected):
    m = load("ex02_indexing_masks")
    assert m.top_k_indices(np.array(x), k).tolist() == expected


def test_top_k_matches_all_rungs_on_random_ties(load):
    m = load("ex02_indexing_masks")
    rng = np.random.default_rng(1)
    for _ in range(50):
        x = rng.integers(0, 6, size=int(rng.integers(1, 40)))   # many ties
        k = int(rng.integers(0, x.size + 1))
        fast = m.top_k_indices(x, k)
        assert np.array_equal(fast, m.top_k_indices_sort(x, k))
        assert np.array_equal(fast, m.top_k_indices_loop(x, k))


def test_top_k_rejects_bad_k(load):
    m = load("ex02_indexing_masks")
    with pytest.raises(ValueError):
        m.top_k_indices(np.array([1, 2]), 3)


def test_gather_rows(load):
    m = load("ex02_indexing_masks")
    X = np.arange(9).reshape(3, 3)
    assert m.gather_rows(X, np.array([0, 2]), np.array([1, 0])).tolist() == [1, 6]
    assert m.gather_rows(X, np.array([], dtype=int), np.array([], dtype=int)).shape == (0,)
    rng = np.random.default_rng(2)
    r, c = rng.integers(0, 3, 20), rng.integers(0, 3, 20)
    assert m.gather_rows(X, r, c).tolist() == [X[i, j] for i, j in zip(r, c)]
