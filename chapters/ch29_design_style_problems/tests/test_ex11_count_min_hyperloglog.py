import math
import random
from collections import Counter

import pytest


@pytest.fixture
def m(load):
    return load("ex11_count_min_hyperloglog")


def test_docstring(m):
    cms = m.CountMinSketch.for_error(0.01, 0.01)
    assert (cms.width, cms.depth) == (272, 5)
    cms.add("a", 3)
    assert cms.estimate("a") >= 3
    hll = m.HyperLogLog(10)
    for i in range(5):
        hll.add(str(i))
    assert round(hll.count()) == 5


def test_cms_validation(m):
    with pytest.raises(ValueError):
        m.CountMinSketch(0, 3)
    with pytest.raises(ValueError):
        m.CountMinSketch(10, 2).add("x", -1)


def test_cms_unseen_item_with_no_collisions_is_zero(m):
    cms = m.CountMinSketch(1000, 4)
    assert cms.estimate("nothing") == 0
    cms.add("a", 7)
    assert cms.estimate("a") == 7 and cms.total == 7


def test_cms_width_one_returns_total(m):
    cms = m.CountMinSketch(1, 3)
    for s, c in [("a", 2), ("b", 5)]:
        cms.add(s, c)
    assert cms.estimate("a") == cms.estimate("zzz") == 7


@pytest.mark.parametrize("seed", range(3))
def test_cms_never_undercounts_and_error_bound(m, seed):
    rng = random.Random(seed)
    stream = [f"i{rng.randint(0, 2000)}" for _ in range(20_000)]
    cms = m.CountMinSketch.for_error(0.005, 0.01)
    for s in stream:
        cms.add(s)
    exact = Counter(stream)
    errors = [cms.estimate(k) - v for k, v in exact.items()]
    assert min(errors) >= 0
    over = sum(e > 0.005 * len(stream) for e in errors) / len(errors)
    assert over <= 0.01


def test_hll_validation(m):
    for b in (3, 17):
        with pytest.raises(ValueError):
            m.HyperLogLog(b)
    with pytest.raises(ValueError):
        m.HyperLogLog(8).merge(m.HyperLogLog(9))


def test_hll_empty_and_duplicates(m):
    h = m.HyperLogLog(8)
    assert h.count() == 0.0
    for _ in range(1000):
        h.add("same")
    assert round(h.count()) == 1


@pytest.mark.parametrize("n", [100, 5_000, 50_000])
def test_hll_within_four_standard_errors(m, n):
    h = m.HyperLogLog(10)
    for i in range(n):
        h.add(f"x{i}")
    assert abs(h.count() - n) / n < 4 * 1.04 / math.sqrt(1024)


def test_hll_merge_equals_union_sketch(m):
    a, b, both = m.HyperLogLog(9), m.HyperLogLog(9), m.HyperLogLog(9)
    for i in range(3000):
        (a if i % 3 else b).add(f"u{i}")
        both.add(f"u{i}")
    for i in range(1000):                             # overlap does not double count
        a.add(f"u{i}")
        b.add(f"u{i}")
    assert a.merge(b).registers == both.registers


def test_hll_rank_of_all_zero_suffix(m):
    h = m.HyperLogLog(4)
    h.registers = [0] * 16
    # registers can never exceed 64 - b + 1
    for i in range(20_000):
        h.add(str(i))
    assert max(h.registers) <= 61
