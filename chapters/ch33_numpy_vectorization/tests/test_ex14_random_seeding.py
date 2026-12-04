import numpy as np
import pytest


def test_split_example(load):
    m = load("ex14_random_seeding")
    tr, te = m.train_test_indices(10, 0.3, seed=0)
    assert len(te) == 3 and len(tr) == 7
    assert set(tr).isdisjoint(te) and set(tr) | set(te) == set(range(10))
    assert np.all(np.diff(tr) > 0) and np.all(np.diff(te) > 0)


def test_split_reproducible_and_seed_sensitive(load):
    m = load("ex14_random_seeding")
    a = m.train_test_indices(100, 0.2, seed=1)
    b = m.train_test_indices(100, 0.2, seed=1)
    c = m.train_test_indices(100, 0.2, seed=2)
    assert np.array_equal(a[1], b[1]) and not np.array_equal(a[1], c[1])


@pytest.mark.parametrize("n, frac, n_test", [(0, 0.5, 0), (10, 0.0, 0), (10, 1.0, 10), (5, 0.5, 2)])
def test_split_edges(load, n, frac, n_test):
    m = load("ex14_random_seeding")
    tr, te = m.train_test_indices(n, frac, seed=3)
    assert len(te) == n_test and len(tr) == n - n_test


def test_split_bad_frac(load):
    m = load("ex14_random_seeding")
    with pytest.raises(ValueError):
        m.train_test_indices(10, 1.5, seed=0)


def test_bootstrap(load):
    m = load("ex14_random_seeding")
    x = np.random.default_rng(1).exponential(2.0, size=200)
    bm = m.bootstrap_means(x, 2_000, seed=42)
    assert bm.shape == (2_000,)
    assert np.array_equal(bm, m.bootstrap_means(x, 2_000, seed=42))
    se = x.std(ddof=1) / np.sqrt(x.size)
    assert abs(bm.std() - se) < 0.02 and abs(bm.mean() - x.mean()) < 0.05
    loop = m.bootstrap_means_loop(x, 2_000, seed=42)
    assert abs(loop.std() - bm.std()) < 0.02
    assert np.array_equal(m.bootstrap_means(np.array([3.0]), 5, seed=0), np.full(5, 3.0))
    with pytest.raises(ValueError):
        m.bootstrap_means(np.array([]), 5, seed=0)


def test_independent_streams(load):
    m = load("ex14_random_seeding")
    s1 = [g.integers(0, 10**9, size=5) for g in m.independent_streams(99, 3)]
    s2 = [g.integers(0, 10**9, size=5) for g in m.independent_streams(99, 3)]
    assert all(np.array_equal(a, b) for a, b in zip(s1, s2))           # reproducible
    assert not np.array_equal(s1[0], s1[1]) and not np.array_equal(s1[1], s1[2])
    assert all(isinstance(g, np.random.Generator) for g in m.independent_streams(0, 2))
