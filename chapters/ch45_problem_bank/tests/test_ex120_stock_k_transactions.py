import random

import pytest

NAME = "ex120_stock_k_transactions"


def test_examples(load):
    m = load(NAME)
    assert m.solve(2, [2, 4, 1]) == 2
    assert m.solve(2, [3, 2, 6, 5, 0, 3]) == 7
    assert m.solve(0, [1, 5]) == 0


@pytest.mark.parametrize("k, prices, expected", [
    (1, [7, 6, 4, 3, 1], 0), (3, [], 0), (2, [5], 0), (1, [1, 2, 4, 2, 5, 7, 2, 4, 9, 0], 8),
    (2, [1, 2, 4, 2, 5, 7, 2, 4, 9, 0], 13), (10**9, [1, 3, 2, 8, 4, 9], 13),
])
def test_edge_cases(load, k, prices, expected):
    m = load(NAME)
    assert m.solve(k, prices) == expected
    assert m.minimal(k, prices) == expected


def test_random_matches_all_rungs(load):
    m = load(NAME)
    rng = random.Random(120)
    for _ in range(200):
        prices = [rng.randint(0, 20) for _ in range(rng.randint(0, 10))]
        k = rng.randint(0, 6)
        expected = m.brute_force(k, prices)
        assert m.memoised(k, prices) == expected
        assert m.tabulated(k, prices) == expected
        assert m.solve(k, prices) == expected
        assert m.minimal(k, prices) == expected
