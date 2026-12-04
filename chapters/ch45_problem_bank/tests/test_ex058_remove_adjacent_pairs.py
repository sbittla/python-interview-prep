import random

import pytest

NAME = "ex058_remove_adjacent_pairs"


def test_examples(load):
    m = load(NAME)
    assert m.solve("abbaca") == "ca"
    assert m.solve("azxxzy") == "ay"
    assert m.solve("aaa") == "a"


@pytest.mark.parametrize("s, expected", [
    ("", ""), ("a", "a"), ("abba", ""), ("abccba", ""), ("abc", "abc"), ("mississippi", "m"),
])
def test_edge_cases(load, s, expected):
    m = load(NAME)
    assert m.solve(s) == expected
    assert m.minimal(s) == expected


def test_long_cascade(load):
    m = load(NAME)
    assert m.solve("ab" * 25_000 + "ba" * 25_000) == ""


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(58)
    for _ in range(1000):
        s = "".join(rng.choice("abc") for _ in range(rng.randint(0, 14)))
        expected = m.brute_force(s)
        assert m.solve(s) == expected
        assert m.minimal(s) == expected
