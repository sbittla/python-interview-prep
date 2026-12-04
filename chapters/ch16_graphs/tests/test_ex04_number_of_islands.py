import random

import pytest


@pytest.mark.parametrize("grid, expected", [
    (["110", "010", "001"], 2),
    ([], 0),
    (["0"], 0),
    (["1"], 1),
    (["101", "010", "101"], 5),          # diagonals do not connect
    (["111", "101", "111"], 1),          # ring around a lake
])
def test_counts(load, grid, expected):
    m = load("ex04_number_of_islands")
    assert m.solve(grid) == expected


def test_label_islands_row_major(load):
    m = load("ex04_number_of_islands")
    grid = ["11000", "11010", "00100", "00011", "10011"]
    assert m.label_islands(grid) == ["AA000", "AA0B0", "00C00", "000DD", "E00DD"]
    assert grid[0] == "11000"            # caller's grid untouched


def test_flood_fill(load):
    m = load("ex04_number_of_islands")
    img = [[1, 1, 0], [1, 0, 0]]
    assert m.flood_fill(img, 0, 0, 7) == [[7, 7, 0], [7, 0, 0]]
    assert img == [[1, 1, 0], [1, 0, 0]]  # not mutated
    assert m.flood_fill(img, 0, 0, 1) == img   # same colour: no-op, no infinite loop
    assert m.flood_fill(img, 1, 2, 5) == [[1, 1, 5], [1, 5, 5]]


def test_random_against_brute(load):
    m = load("ex04_number_of_islands")
    rng = random.Random(1604)
    for _ in range(300):
        r, c = rng.randint(1, 7), rng.randint(1, 7)
        grid = ["".join(rng.choice("01") for _ in range(c)) for _ in range(r)]
        expected = m.brute_force(grid)
        assert m.solve(grid) == m.dfs_recursive(grid) == expected
        assert len({ch for row in m.label_islands(grid) for ch in row} - {"0"}) == min(expected, 26)


def test_large_all_land_is_iterative(load):
    m = load("ex04_number_of_islands")
    assert m.solve(["1" * 300] * 300) == 1
