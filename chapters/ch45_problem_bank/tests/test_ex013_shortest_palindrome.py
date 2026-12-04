import random

import pytest

NAME = "ex013_shortest_palindrome"


def test_examples(load):
    m = load(NAME)
    assert m.solve("aacecaaa") == "aaacecaaa"
    assert m.solve("abcd") == "dcbabcd"
    assert m.solve("") == ""


@pytest.mark.parametrize("s, expected", [
    ("a", "a"), ("aaaa", "aaaa"), ("racecar", "racecar"), ("abab", "babab"),
    ("#a", "a#a"), ("ab#ba#c", "c#ab#ba#c"), ("ba", "aba"),
])
def test_edge_cases(load, s, expected):
    m = load(NAME)
    assert m.solve(s) == expected
    assert m.minimal(s) == expected


def test_prefix_function(load):
    m = load(NAME)
    assert m.prefix_function(list("aabaaab")) == [0, 1, 0, 1, 2, 2, 3]


def test_large_input_is_linear(load):
    m = load(NAME)
    big = "a" * 25_000 + "b" + "a" * 25_000 + "c"
    out = m.solve(big)
    assert out == "c" + big
    worst = "a" * 20_000 + "b" + "a" * 19_999
    out = m.solve(worst)
    assert out == "a" * 19_999 + "b" + worst and out == out[::-1]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(13)
    for _ in range(600):
        s = "".join(rng.choice("ab#") for _ in range(rng.randint(0, 10)))
        expected = m.brute_force(s)
        assert expected == expected[::-1] and expected.endswith(s)
        assert m.solve(s) == expected
        assert m.minimal(s) == expected
