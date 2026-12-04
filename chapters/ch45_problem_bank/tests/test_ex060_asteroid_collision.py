import random

import pytest

NAME = "ex060_asteroid_collision"


def test_examples(load):
    m = load(NAME)
    assert m.solve([5, 10, -5]) == [5, 10]
    assert m.solve([8, -8]) == []
    assert m.solve([10, 2, -5]) == [10]
    assert m.solve([-2, -1, 1, 2]) == [-2, -1, 1, 2]


@pytest.mark.parametrize("row, expected", [
    ([], []),
    ([-3, 4], [-3, 4]),
    ([1, 2, 3, -10], [-10]),
    ([3, -3, 4, -1, -5], [-5]),
    ([1, -2, -2, -2], [-2, -2, -2]),
    ([2, -1, -1, -2], []),
])
def test_edge_cases(load, row, expected):
    m = load(NAME)
    assert m.solve(row) == expected
    assert m.minimal(row) == expected


def test_does_not_mutate_input(load):
    m = load(NAME)
    row = [5, -5, 3]
    m.solve(row)
    assert row == [5, -5, 3]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(60)
    for _ in range(2000):
        row = [rng.choice([-1, 1]) * rng.randint(1, 4) for _ in range(rng.randint(0, 10))]
        expected = m.brute_force(row)
        assert m.solve(row) == expected
        assert m.minimal(row) == expected
