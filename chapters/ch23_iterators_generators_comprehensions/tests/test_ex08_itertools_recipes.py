from itertools import count, islice

import pytest


@pytest.mark.parametrize("s, expected", [
    ("aaabccdd", [("a", 3), ("b", 1), ("c", 2), ("d", 2)]),
    ("", []),
    ("x", [("x", 1)]),
    ("abab", [("a", 1), ("b", 1), ("a", 1), ("b", 1)]),
])
def test_rle_roundtrip(load, s, expected):
    m = load("ex08_itertools_recipes")
    assert m.run_length_encode(s) == expected
    assert m.run_length_decode(expected) == s


def test_running_max(load):
    m = load("ex08_itertools_recipes")
    assert m.running_max([3, 1, 4, 1, 5]) == [3, 3, 4, 4, 5]
    assert m.running_max([]) == []
    assert m.running_max([-5, -7, -1]) == [-5, -5, -1]
    assert m.running_max(iter([2, 1])) == [2, 2]


def test_unique_everseen(load):
    m = load("ex08_itertools_recipes")
    assert list(m.unique_everseen("AAAABBBCCDAABBB")) == ["A", "B", "C", "D"]
    assert list(m.unique_everseen("aAbBcCa", key=str.lower)) == ["a", "b", "c"]
    assert list(m.unique_everseen([])) == []
    # lazy: works on an infinite iterator
    assert list(islice(m.unique_everseen(n % 5 for n in count()), 5)) == [0, 1, 2, 3, 4]


def test_roundrobin(load):
    m = load("ex08_itertools_recipes")
    assert list(m.roundrobin("ABC", "D", "EF")) == ["A", "D", "E", "B", "F", "C"]
    assert list(m.roundrobin()) == []
    assert list(m.roundrobin("", "ab", "")) == ["a", "b"]
    assert list(islice(m.roundrobin(count(), "xy"), 6)) == [0, "x", 1, "y", 2, 3]


@pytest.mark.parametrize("n", range(5))
def test_powerset(load, n):
    m = load("ex08_itertools_recipes")
    ps = m.powerset(range(n))
    assert len(ps) == 2 ** n and len(set(ps)) == 2 ** n
    assert [len(t) for t in ps] == sorted(len(t) for t in ps)   # smallest first
    assert ps[0] == ()
