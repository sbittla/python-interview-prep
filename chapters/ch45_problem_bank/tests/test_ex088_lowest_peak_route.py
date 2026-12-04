import random

import pytest

NAME = "ex088_lowest_peak_route"


def test_examples(load):
    m = load(NAME)
    assert m.solve([[0, 2], [1, 3]]) == 3
    spiral = [[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16],
              [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]]
    assert m.solve(spiral) == 16
    assert m.solve([[7]]) == 7


@pytest.mark.parametrize(
    "grid, expected",
    [
        ([[5, 1, 9]], 9),
        ([[9], [1], [2]], 9),
        ([[1, 9, 1], [1, 9, 1], [1, 1, 1]], 1),
        ([[3, 3], [3, 3]], 3),
        ([[1, 8, 2], [9, 9, 3], [4, 5, 1]], 8),
    ],
)
def test_edge_cases(load, grid, expected):
    m = load(NAME)
    assert m.solve(grid) == expected
    assert m.minimal(grid) == expected
    assert m.binary_search(grid) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(88)
    for _ in range(300):
        rows, cols = rng.randint(1, 6), rng.randint(1, 6)
        grid = [[rng.randint(0, 9) for _ in range(cols)] for _ in range(rows)]
        expected = m.brute_force(grid)
        assert m.solve(grid) == expected
        assert m.minimal(grid) == expected
        assert m.binary_search(grid) == expected
