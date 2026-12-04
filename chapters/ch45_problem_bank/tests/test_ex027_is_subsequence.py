import random

import pytest

NAME = "ex027_is_subsequence"


def test_examples(load):
    m = load(NAME)
    assert m.solve("ace", "abcde") is True
    assert m.solve("aec", "abcde") is False
    assert m.solve("", "abc") is True


@pytest.mark.parametrize("s, t, expected", [
    ("", "", True),
    ("aa", "a", False),
    ("abc", "", False),
    ("ca", "abc", False),
    ("aaa", "baaab", True),
    ("abc", "abc", True),
])
def test_edge_cases(load, s, t, expected):
    m = load(NAME)
    assert m.solve(s, t) is expected
    assert m.minimal(s, t) is expected
    assert m.SubsequenceIndex(t).contains(s) is expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(27)
    for _ in range(300):
        t = "".join(rng.choice("abc") for _ in range(rng.randint(0, 9)))
        s = "".join(rng.choice("abc") for _ in range(rng.randint(0, 4)))
        expected = m.brute_force(s, t)
        assert m.solve(s, t) == expected
        assert m.minimal(s, t) == expected
        assert m.SubsequenceIndex(t).contains(s) == expected


def test_index_reused_for_many_queries(load):
    m = load(NAME)
    rng = random.Random(270)
    t = "".join(rng.choice("abcd") for _ in range(500))
    index = m.SubsequenceIndex(t)
    for _ in range(200):
        s = "".join(rng.choice("abcde") for _ in range(rng.randint(0, 40)))
        assert index.contains(s) == m.solve(s, t)
