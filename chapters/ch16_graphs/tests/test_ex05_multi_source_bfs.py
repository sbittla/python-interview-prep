import random

import pytest


@pytest.mark.parametrize("grid, expected", [
    ([[2, 1, 1], [1, 1, 0], [0, 1, 1]], 4),
    ([[2, 1, 1], [0, 1, 1], [1, 0, 1]], -1),
    ([[0, 2]], 0),                       # nothing fresh
    ([[1]], -1),                         # fresh, no rotten
    ([[0]], 0),
    ([[2, 2], [1, 1]], 1),               # two sources rot in parallel
])
def test_rotting(load, grid, expected):
    m = load("ex05_multi_source_bfs")
    before = [row[:] for row in grid]
    assert m.solve(grid) == expected
    assert grid == before                # input not mutated


def test_trace_layers_equal_minutes(load):
    m = load("ex05_multi_source_bfs")
    grid = [[2, 1, 1], [1, 1, 0], [0, 1, 1]]
    assert len(m.rot_trace(grid)) - 1 == m.solve(grid)


def test_nearest_zero_example(load):
    m = load("ex05_multi_source_bfs")
    assert m.nearest_zero([[0, 0, 0], [0, 1, 0], [1, 1, 1]]) == [[0, 0, 0], [0, 1, 0], [1, 2, 1]]
    assert m.nearest_zero([[0]]) == [[0]]


def test_random_against_brute(load):
    m = load("ex05_multi_source_bfs")
    rng = random.Random(1605)
    for _ in range(300):
        r, c = rng.randint(1, 6), rng.randint(1, 6)
        g = [[rng.choice((0, 1, 1, 2)) for _ in range(c)] for _ in range(r)]
        assert m.solve(g) == m.brute_force(g)
        mat = [[rng.choice((0, 1, 1, 1)) for _ in range(c)] for _ in range(r)]
        mat[rng.randrange(r)][rng.randrange(c)] = 0
        assert m.nearest_zero(mat) == m.nearest_zero_brute(mat)
