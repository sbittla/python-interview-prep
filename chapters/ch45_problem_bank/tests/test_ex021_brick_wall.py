import random

import pytest

NAME = "ex021_brick_wall"


def test_examples(load):
    m = load(NAME)
    assert m.solve([[1, 2, 2, 1], [3, 1, 2], [1, 3, 2], [2, 4], [3, 1, 2], [1, 3, 1, 1]]) == 2
    assert m.solve([[1], [1], [1]]) == 3


@pytest.mark.parametrize("wall, expected", [
    ([[5]], 1), ([[2, 3], [3, 2]], 1), ([[1, 1], [1, 1]], 0), ([[2**31 - 2, 1], [2**31 - 1]], 1),
])
def test_edge_cases(load, wall, expected):
    m = load(NAME)
    assert m.solve(wall) == expected
    assert m.minimal(wall) == expected


def test_best_position(load):
    m = load(NAME)
    assert m.best_position([[1, 2, 2, 1], [3, 1, 2], [1, 3, 2], [2, 4], [3, 1, 2], [1, 3, 1, 1]]) == 4
    assert m.best_position([[3]]) is None


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(21)
    for _ in range(300):
        width = rng.randint(1, 10)
        wall = []
        for _ in range(rng.randint(1, 5)):
            row, left = [], width
            while left:
                w = rng.randint(1, left)
                row.append(w)
                left -= w
            wall.append(row)
        expected = m.brute_force(wall)
        assert m.solve(wall) == expected
        assert m.minimal(wall) == expected
