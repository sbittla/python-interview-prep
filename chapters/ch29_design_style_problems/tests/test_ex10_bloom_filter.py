import math

import pytest


@pytest.fixture
def m(load):
    return load("ex10_bloom_filter")


def test_docstring_sizing(m):
    bf = m.BloomFilter.for_capacity(1000, 0.01)
    assert (bf.m, bf.k) == (9586, 7)
    bf.add("alice")
    assert "alice" in bf and "bob" not in bf


@pytest.mark.parametrize("n, p", [(1000, 0.01), (5000, 0.001), (10, 0.1)])
def test_sizing_formula(m, n, p):
    bf = m.BloomFilter.for_capacity(n, p)
    assert bf.m == math.ceil(-n * math.log(p) / math.log(2) ** 2)
    assert bf.k == max(1, round(bf.m / n * math.log(2)))


def test_invalid_parameters(m):
    for args in [(0, 3), (10, 0), (-5, 1)]:
        with pytest.raises(ValueError):
            m.BloomFilter(*args)


def test_empty_filter_contains_nothing(m):
    bf = m.BloomFilter(64, 3)
    assert not any(f"x{i}" in bf for i in range(100)) and bf.fill_ratio() == 0


def test_hashing_is_deterministic(m):
    assert m._hashes("same") == m._hashes("same")
    assert m._hashes("a")[1] % 2 == 1                 # h2 forced odd, never 0


def test_no_false_negatives_and_fp_rate_near_theory(m):
    bf = m.BloomFilter.for_capacity(2000, 0.02)
    members = [f"member-{i}" for i in range(2000)]
    for s in members:
        bf.add(s)
    assert all(s in bf for s in members)
    probes = [f"probe-{i}" for i in range(20_000)]
    rate = sum(s in bf for s in probes) / len(probes)
    assert 0.01 < rate < 0.03
    assert abs(bf.expected_fp_rate() - 0.02) < 0.002


def test_overfilling_raises_fp_rate(m):
    bf = m.BloomFilter.for_capacity(100, 0.01)
    probes = [f"p{i}" for i in range(5000)]
    for i in range(100):
        bf.add(f"m{i}")
    low = sum(s in bf for s in probes)
    for i in range(100, 1000):
        bf.add(f"m{i}")
    high = sum(s in bf for s in probes)
    assert high > 10 * max(low, 1) and bf.fill_ratio() > 0.9


def test_unicode_items(m):
    bf = m.BloomFilter(256, 4)
    bf.add("naïve café")
    assert "naïve café" in bf
