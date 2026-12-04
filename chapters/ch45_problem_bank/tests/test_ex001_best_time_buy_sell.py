import random

import pytest

NAME = "ex001_best_time_buy_sell"


def test_examples(load):
    m = load(NAME)
    assert m.solve([7, 1, 5, 3, 6, 4]) == 5
    assert m.solve([7, 6, 4, 3, 1]) == 0
    assert m.best_days([7, 1, 5, 3, 6, 4]) == (1, 4)


@pytest.mark.parametrize("prices, expected", [
    ([], 0), ([4], 0), ([3, 3, 3], 0), ([5, 9, 1, 2], 4), ([1, 2], 1), ([2, 1], 0),
])
def test_edge_cases(load, prices, expected):
    m = load(NAME)
    assert m.solve(prices) == expected
    assert m.minimal(prices) == expected


def test_best_days_none_and_value(load):
    m = load(NAME)
    assert m.best_days([3, 3, 3]) is None
    assert m.best_days([]) is None
    assert m.best_days([5, 9, 1, 2]) == (0, 1)


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(1)
    for _ in range(300):
        prices = [rng.randint(0, 20) for _ in range(rng.randint(0, 15))]
        expected = m.brute_force(prices)
        assert m.solve(prices) == expected
        assert m.minimal(prices) == expected
        days = m.best_days(prices)
        if expected == 0:
            assert days is None
        else:
            i, j = days
            assert i < j and prices[j] - prices[i] == expected
