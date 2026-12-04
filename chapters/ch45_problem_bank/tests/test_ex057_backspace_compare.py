import random

import pytest

NAME = "ex057_backspace_compare"


def test_examples(load):
    m = load(NAME)
    assert m.solve("ab#c", "ad#c") is True
    assert m.solve("a##c", "#a#c") is True
    assert m.solve("a#c", "b") is False


@pytest.mark.parametrize("s, t, expected", [
    ("", "", True),
    ("###a", "a", True),
    ("a#", "##", True),
    ("xa#", "x", True),
    ("abc", "abcd#e", False),
    ("a", "", False),
    ("bxj##tw", "bxo#j##tw", True),
])
def test_edge_cases(load, s, t, expected):
    m = load(NAME)
    assert m.solve(s, t) is expected
    assert m.minimal(s, t) is expected
    assert m.brute_force(s, t) is expected


def test_long_input(load):
    m = load(NAME)
    s = "a" * 50_000 + "#" * 50_000 + "z"
    assert m.solve(s, "z") and m.minimal(s, "z")


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(57)
    for _ in range(2000):
        s = "".join(rng.choice("ab#") for _ in range(rng.randint(0, 10)))
        t = "".join(rng.choice("ab#") for _ in range(rng.randint(0, 10)))
        expected = m.brute_force(s, t)
        assert m.solve(s, t) == expected
        assert m.minimal(s, t) == expected
