import random

import pytest

NAME = "ex038_longest_k_distinct"


def test_examples(load):
    m = load(NAME)
    assert m.solve("eceba", 2) == 3
    assert m.solve([1, 2, 3, 2, 2], 2) == 4
    assert m.best_window("aabbcc", 1) == "aa"


@pytest.mark.parametrize("seq, k, expected", [
    ("abc", 0, 0),
    ("abaccc", 5, 6),
    ("", 2, 0),
    ("aa", 1, 2),
    ([3, 3, 3, 1, 2, 1, 1, 2, 3, 3, 4], 2, 5),
])
def test_edge_cases(load, seq, k, expected):
    m = load(NAME)
    assert m.solve(seq, k) == expected
    assert m.minimal(seq, k) == expected
    assert m.last_position(seq, k) == expected


def test_best_window_is_leftmost(load):
    m = load(NAME)
    assert m.best_window("abcab", 2) == "ab"
    assert m.best_window("abc", 0) == ""
    assert m.best_window([1, 1, 2, 2], 1) == [1, 1]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(38)
    for _ in range(400):
        s = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 14)))
        k = rng.randint(0, 5)
        expected = m.brute_force(s, k)
        assert m.solve(s, k) == expected
        assert m.minimal(s, k) == expected
        assert m.last_position(s, k) == expected
        window = m.best_window(s, k)
        assert len(window) == expected and len(set(window)) <= k
