from itertools import count

import pytest


def test_first(load):
    m = load("ex09_lazy_evaluation")
    assert m.first([1, 4, 9, 16], lambda x: x > 5) == 9
    assert m.first([], lambda x: True, "none") == "none"
    assert m.first([1, 2], lambda x: x > 5) is None
    assert m.first(count(1), lambda n: n % 97 == 0) == 97
    assert m.first([0, "", None, 3], bool) == 3


def test_first_stops_consuming(load):
    m = load("ex09_lazy_evaluation")
    it = iter([1, 5, 7, 9])
    assert m.first(it, lambda x: x > 3) == 5
    assert list(it) == [7, 9]


def test_probe_counts(load):
    m = load("ex09_lazy_evaluation")
    p = m.Probe("abc")
    assert iter(p) is p
    assert next(p) == "a" and p.pulled == 1
    assert list(p) == ["b", "c"] and p.pulled == 3
    with pytest.raises(StopIteration):
        next(p)
    assert p.pulled == 3


def test_eager_vs_lazy_work(load):
    m = load("ex09_lazy_evaluation")
    eager, lazy = m.Probe(range(1000)), m.Probe(range(1000))
    assert m.eager_first_square_over(eager, 50) == m.lazy_first_square_over(lazy, 50) == 64
    assert eager.pulled == 1000 and lazy.pulled == 9
    assert m.eager_first_square_over([1, 2], 50) is None
    assert m.lazy_first_square_over([1, 2], 50) is None


def test_any_all_short_circuit(load):
    m = load("ex09_lazy_evaluation")
    p = m.Probe([2, 4, 5, 6, 8])
    assert all(x % 2 == 0 for x in p) is False and p.pulled == 3
