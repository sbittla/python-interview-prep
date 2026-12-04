import random

import pytest

NAME = "ex096_grow_capital"


def test_examples(load):
    m = load(NAME)
    assert m.solve(2, 0, [1, 2, 3], [0, 1, 1]) == 4
    assert m.solve(3, 0, [1, 2, 3], [0, 1, 2]) == 6
    assert m.solve(1, 0, [5], [1]) == 0


@pytest.mark.parametrize(
    "k, w, profits, capital, expected",
    [
        (10, 1, [1, 1, 1], [0, 1, 2], 4),
        (2, 5, [0, 0, 7], [5, 5, 6], 5),
        (1, 5, [0, 3, 7], [5, 5, 6], 8),
        (2, 5, [0, 3, 7], [5, 5, 6], 15),
    ],
)
def test_edge_cases(load, k, w, profits, capital, expected):
    m = load(NAME)
    assert m.solve(k, w, profits, capital) == expected
    assert m.minimal(k, w, profits, capital) == expected
    assert m.greedy_scan(k, w, profits, capital) == expected


def test_large_chain(load):
    m = load(NAME)
    n = 100_000
    assert m.solve(n, 0, [1] * n, list(range(n))) == n


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(96)
    for _ in range(200):
        n = rng.randint(1, 5)
        profits = [rng.randint(0, 5) for _ in range(n)]
        capital = [rng.randint(0, 8) for _ in range(n)]
        k, w = rng.randint(1, 4), rng.randint(0, 4)
        expected = m.brute_force(k, w, profits, capital)
        assert m.solve(k, w, profits, capital) == expected
        assert m.minimal(k, w, profits, capital) == expected
        assert m.greedy_scan(k, w, profits, capital) == expected
