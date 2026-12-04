import random

import pytest

NAME = "ex066_maximal_rectangle"


def test_examples(load):
    m = load(NAME)
    assert m.solve(["10100", "10111", "11111", "10010"]) == 6
    assert m.solve(["0"]) == 0
    assert m.solve(["111", "111"]) == 6


@pytest.mark.parametrize("grid, expected", [
    ([], 0),
    ([""], 0),
    (["1"], 1),
    (["1", "1", "1", "0", "1"], 3),
    (["0110", "0110", "1111"], 6),
    (["101"], 1),
])
def test_edge_cases(load, grid, expected):
    m = load(NAME)
    assert m.solve(grid) == expected
    assert m.minimal(grid) == expected
    assert m.brute_force(grid) == expected


def test_histogram(load):
    m = load(NAME)
    assert m.largest_in_histogram([2, 1, 5, 6, 2, 3]) == 10
    assert m.largest_in_histogram([]) == 0


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(66)
    for _ in range(400):
        rows, cols = rng.randint(1, 7), rng.randint(1, 7)
        p = rng.random()
        grid = ["".join("1" if rng.random() < p else "0" for _ in range(cols)) for _ in range(rows)]
        expected = m.brute_force(grid)
        assert m.solve(grid) == expected
        assert m.minimal(grid) == expected
