import random

import pytest

NAME = "ex123_two_city_scheduling"


def test_examples(load):
    m = load(NAME)
    assert m.solve([[10, 20], [30, 200], [400, 50], [30, 20]]) == 110
    assert m.solve([[5, 5], [7, 7]]) == 12
    assert m.solve([]) == 0


@pytest.mark.parametrize("costs, expected", [
    ([[1, 100], [2, 100]], 101),                       # quota forces one to B
    ([[1, 100], [2, 100], [3, 100], [4, 100]], 203),
    ([[3, 3], [3, 3], [3, 3], [3, 3]], 12),
])
def test_edge_cases(load, costs, expected):
    m = load(NAME)
    assert m.solve(costs) == expected
    assert m.minimal(costs) == expected
    assert m.dp(costs) == expected
    assert m.brute_force(costs) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(123)
    for _ in range(300):
        costs = [[rng.randint(1, 50), rng.randint(1, 50)] for _ in range(2 * rng.randint(0, 5))]
        expected = m.brute_force(costs)
        assert m.solve(costs) == expected
        assert m.minimal(costs) == expected
        assert m.dp(costs) == expected
