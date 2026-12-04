import random

import pytest

NAME = "ex111_largest_square_of_ones"


def test_examples(load):
    m = load(NAME)
    assert m.solve([[1, 0, 1, 0, 0], [1, 0, 1, 1, 1], [1, 1, 1, 1, 1], [1, 0, 0, 1, 0]]) == 4
    assert m.solve([[0, 1], [1, 0]]) == 1
    assert m.solve([[0]]) == 0


@pytest.mark.parametrize("grid, expected", [
    ([], 0), ([[]], 0), ([[1] * 6], 1), ([[1]] * 6, 1), ([[1] * 7 for _ in range(5)], 25),
    ([[1, 1, 0], [1, 1, 1], [0, 1, 1]], 4),
])
def test_edge_cases(load, grid, expected):
    m = load(NAME)
    assert m.solve(grid) == expected
    assert m.minimal(grid) == expected


def test_random_matches_all_rungs(load):
    m = load(NAME)
    rng = random.Random(111)
    for _ in range(200):
        rows, cols = rng.randint(1, 7), rng.randint(1, 7)
        p = rng.choice([0.5, 0.8, 0.95])
        grid = [[int(rng.random() < p) for _ in range(cols)] for _ in range(rows)]
        expected = m.brute_force(grid)
        assert m.memoised(grid) == expected
        assert m.tabulated(grid) == expected
        assert m.solve(grid) == expected
        assert m.minimal(grid) == expected
