import random

import pytest

NAME = "ex017_ransom_note"


def test_examples(load):
    m = load(NAME)
    assert m.solve("aa", "aab") is True
    assert m.solve("aa", "ab") is False
    assert m.missing("Hello!", "hello") == {"!": 1, "H": 1}


@pytest.mark.parametrize("note, magazine, expected", [
    ("", "", True), ("", "xyz", True), ("A", "a", False), ("a b", "ab", False), ("a b", "b a", True),
    ("abc", "ab", False), ("aab", "baa", True),
])
def test_edge_cases(load, note, magazine, expected):
    m = load(NAME)
    assert m.solve(note, magazine) is expected
    assert m.minimal(note, magazine) is expected
    assert (m.missing(note, magazine) == {}) is expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(17)
    for _ in range(800):
        note = "".join(rng.choice("abA ") for _ in range(rng.randint(0, 6)))
        mag = "".join(rng.choice("abA ") for _ in range(rng.randint(0, 9)))
        expected = m.brute_force(note, mag)
        assert m.solve(note, mag) == expected
        assert m.minimal(note, mag) == expected
