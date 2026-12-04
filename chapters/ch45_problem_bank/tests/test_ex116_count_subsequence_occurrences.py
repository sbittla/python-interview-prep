import random
from itertools import combinations
from math import comb

import pytest

NAME = "ex116_count_subsequence_occurrences"


def test_examples(load):
    m = load(NAME)
    assert m.solve("rabbbit", "rabbit") == 3
    assert m.solve("babgbag", "bag") == 5
    assert m.solve("abc", "") == 1


@pytest.mark.parametrize("s, t, expected", [
    ("", "", 1), ("", "a", 0), ("ab", "abc", 0), ("aaaa", "aa", 6), ("abcabc", "abc", 4), ("xyz", "a", 0),
])
def test_edge_cases(load, s, t, expected):
    m = load(NAME)
    assert m.solve(s, t) == expected
    assert m.minimal(s, t) == expected


def test_big_exact(load):
    m = load(NAME)
    assert m.solve("a" * 1000, "aaa") == comb(1000, 3)


def test_random_matches_all_rungs(load):
    m = load(NAME)
    rng = random.Random(116)
    for _ in range(200):
        s = "".join(rng.choice("ab") for _ in range(rng.randint(0, 9)))
        t = "".join(rng.choice("ab") for _ in range(rng.randint(0, 4)))
        expected = sum("".join(c) == t for c in combinations(s, len(t)))
        assert m.brute_force(s, t) == expected
        assert m.memoised(s, t) == expected
        assert m.tabulated(s, t) == expected
        assert m.solve(s, t) == expected
        assert m.minimal(s, t) == expected
