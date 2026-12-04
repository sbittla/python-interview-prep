import random

import pytest

NAME = "ex098_rain_on_a_relief_map"


def test_examples(load):
    m = load(NAME)
    assert m.solve([[1, 4, 3, 1, 3, 2], [3, 2, 1, 3, 2, 4], [2, 3, 3, 2, 3, 1]]) == 4
    assert m.solve([[3, 3, 3], [3, 1, 3], [3, 3, 3]]) == 2
    assert m.solve([[5]]) == 0


@pytest.mark.parametrize(
    "grid, expected",
    [
        ([], 0),
        ([[1, 0, 1], [1, 0, 1]], 0),
        ([[3, 3, 3, 3], [3, 0, 0, 1], [3, 3, 3, 3]], 2),
        ([[9, 9, 9, 9, 9], [9, 2, 9, 1, 9], [9, 9, 9, 9, 9]], 15),
        ([[5, 5, 5, 5, 5], [5, 1, 1, 1, 5], [5, 1, 3, 1, 5], [5, 1, 1, 1, 5], [5, 5, 5, 5, 5]], 34),
    ],
)
def test_edge_cases(load, grid, expected):
    m = load(NAME)
    assert m.solve(grid) == expected
    assert m.minimal(grid) == expected
    assert m.relaxation(grid) == expected


def test_large_walled_basin(load):
    m = load(NAME)
    size = 200
    rim = [[7 if r in (0, size - 1) or c in (0, size - 1) else 0 for c in range(size)] for r in range(size)]
    assert m.solve(rim) == 7 * (size - 2) ** 2


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(98)
    for _ in range(200):
        rows, cols = rng.randint(1, 6), rng.randint(1, 6)
        grid = [[rng.randint(0, 6) for _ in range(cols)] for _ in range(rows)]
        expected = m.brute_force(grid)
        assert m.solve(grid) == expected
        assert m.minimal(grid) == expected
        assert m.relaxation(grid) == expected
