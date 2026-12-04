import random

import pytest

NAME = "ex036_longest_repeating_replacement"


def test_examples(load):
    m = load(NAME)
    assert m.solve("ABAB", 2) == 4
    assert m.solve("AABABBA", 1) == 4
    assert m.solve("ABCD", 0) == 1


@pytest.mark.parametrize("s, k, expected", [
    ("", 2, 0),
    ("ZZZZ", 0, 4),
    ("AB", 5, 2),
    ("ABBBCCCCAB", 2, 6),
    ("A", 0, 1),
])
def test_edge_cases(load, s, k, expected):
    m = load(NAME)
    assert m.solve(s, k) == expected
    assert m.minimal(s, k) == expected
    assert m.per_letter(s, k) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(36)
    for _ in range(300):
        s = "".join(rng.choice("ABC") for _ in range(rng.randint(0, 14)))
        k = rng.randint(0, 4)
        expected = m.brute_force(s, k)
        assert m.solve(s, k) == expected
        assert m.minimal(s, k) == expected
        assert m.per_letter(s, k) == expected
