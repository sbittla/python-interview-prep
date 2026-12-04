import random

import pytest

NAME = "ex108_fewest_perfect_squares"


def test_examples(load):
    m = load(NAME)
    assert m.solve(12) == 3
    assert m.solve(13) == 2
    assert m.solve(7) == 4


@pytest.mark.parametrize("n, expected", [(0, 0), (1, 1), (2, 2), (3, 3), (4, 1), (28, 4), (100, 1), (10**12 + 7, 4)])
def test_edge_cases(load, n, expected):
    m = load(NAME)
    assert m.solve(n) == expected


def test_small_rungs(load):
    m = load(NAME)
    for n in range(0, 25):
        assert m.brute_force(n) == m.memoised(n) == m.tabulated(n) == m.minimal(n) == m.solve(n)


def test_random_matches_table(load):
    m = load(NAME)
    rng = random.Random(108)
    for _ in range(100):
        n = rng.randint(0, 2000)
        assert m.solve(n) == m.tabulated(n) == m.minimal(n)
