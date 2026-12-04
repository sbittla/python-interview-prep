import random

import pytest

NAME = "ex061_decode_string"


def test_examples(load):
    m = load(NAME)
    assert m.solve("3[a]2[bc]") == "aaabcbc"
    assert m.solve("3[a2[c]]") == "accaccacc"
    assert m.solve("ab2[x]y") == "abxxy"


@pytest.mark.parametrize("s, expected", [
    ("", ""),
    ("xyz", "xyz"),
    ("10[a]", "a" * 10),
    ("2[a]bc", "aabc"),
    ("2[2[2[a]]]", "a" * 8),
    ("1[]", ""),
    ("12[z]3[]q", "z" * 12 + "q"),
])
def test_edge_cases(load, s, expected):
    m = load(NAME)
    assert m.solve(s) == expected
    assert m.minimal(s) == expected


def _random_encoded(rng, depth):
    parts = []
    for _ in range(rng.randint(0, 3)):
        if depth and rng.random() < 0.4:
            parts.append(f"{rng.randint(1, 12)}[{_random_encoded(rng, depth - 1)}]")
        else:
            parts.append(rng.choice("abc"))
    return "".join(parts)


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(61)
    for _ in range(500):
        s = _random_encoded(rng, 3)
        expected = m.brute_force(s)
        assert m.solve(s) == expected
        assert m.minimal(s) == expected
