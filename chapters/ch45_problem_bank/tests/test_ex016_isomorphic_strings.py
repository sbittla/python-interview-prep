import random

import pytest

NAME = "ex016_isomorphic_strings"


def test_examples(load):
    m = load(NAME)
    assert m.solve("egg", "add") is True
    assert m.solve("foo", "bar") is False
    assert m.solve("badc", "baba") is False


@pytest.mark.parametrize("s, t, expected", [
    ("", "", True), ("ab", "aa", False), ("aa", "ab", False), ("abc", "ab", False),
    ("aab", "abb", False), ("paper", "title", True), ("éé", "zz", True), ("ab", "ba", True),
])
def test_edge_cases(load, s, t, expected):
    m = load(NAME)
    assert m.solve(s, t) is expected
    assert bool(m.minimal(s, t)) is expected


def test_shape(load):
    m = load(NAME)
    assert m.shape("paper") == m.shape("title") == (0, 1, 0, 2, 3)


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(16)
    for _ in range(800):
        n = rng.randint(0, 7)
        s = "".join(rng.choice("abc") for _ in range(n))
        t = "".join(rng.choice("xyz") for _ in range(n + rng.choice([0, 0, 0, 1])))
        expected = m.brute_force(s, t)
        assert m.solve(s, t) == expected
        assert bool(m.minimal(s, t)) == expected
        if len(s) == len(t):
            assert (m.shape(s) == m.shape(t)) == expected
