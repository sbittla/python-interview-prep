import random

import pytest

NAME = "ex080_two_ocean_drainage"


def test_examples(load):
    m = load(NAME)
    grid = [[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]]
    assert m.solve(grid) == [(0, 4), (1, 3), (1, 4), (2, 2), (3, 0), (3, 1), (4, 0)]
    assert m.solve([[1]]) == [(0, 0)]
    assert m.solve([]) == []


@pytest.mark.parametrize(
    "grid, expected",
    [
        ([[3, 1, 2]], [(0, 0), (0, 1), (0, 2)]),
        ([[3], [1], [2]], [(0, 0), (1, 0), (2, 0)]),
        ([[3, 3, 3], [3, 1, 3], [3, 3, 3]], [(0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1), (2, 2)]),
        ([[2, 1], [1, 2]], [(0, 0), (0, 1), (1, 0), (1, 1)]),
        ([[]], []),
    ],
)
def test_edge_cases(load, grid, expected):
    m = load(NAME)
    assert m.solve(grid) == expected
    assert m.minimal(grid) == expected


def test_large_flat_no_recursion_error(load):
    m = load(NAME)
    assert len(m.solve([[5] * 200 for _ in range(200)])) == 40_000


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(80)
    for _ in range(200):
        rows, cols = rng.randint(1, 6), rng.randint(1, 6)
        grid = [[rng.randint(0, 4) for _ in range(cols)] for _ in range(rows)]
        expected = m.brute_force(grid)
        assert m.solve(grid) == expected
        assert m.minimal(grid) == expected
