import random

import pytest

NAME = "ex034_max_vowels_in_window"


def test_examples(load):
    m = load(NAME)
    assert m.solve("abciiidef", 3) == 3
    assert m.solve("leetcode", 3) == 2
    assert m.best_window("rhythm", 2) == (0, "rh")


@pytest.mark.parametrize("s, k, expected", [
    ("aeiou", 2, 2),
    ("bcdbcd", 6, 0),
    ("a", 1, 1),
    ("yyyy", 2, 0),
    ("bab", 3, 1),
])
def test_edge_cases(load, s, k, expected):
    m = load(NAME)
    assert m.solve(s, k) == expected
    assert m.minimal(s, k) == expected


def test_leftmost_window(load):
    m = load(NAME)
    assert m.best_window("xaxxa", 2) == (0, "xa")
    assert m.best_window("bcaeb", 2) == (2, "ae")


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(34)
    for _ in range(300):
        s = "".join(rng.choice("abeixyz") for _ in range(rng.randint(1, 15)))
        k = rng.randint(1, len(s))
        expected = m.brute_force(s, k)
        assert m.solve(s, k) == expected
        assert m.minimal(s, k) == expected
        assert m.prefix_counts(s, k) == expected
        start, window = m.best_window(s, k)
        assert len(window) == k and sum(c in "aeiou" for c in window) == expected
        assert all(sum(c in "aeiou" for c in s[i:i + k]) < expected for i in range(start))
