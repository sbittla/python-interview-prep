import random

import pytest

NAME = "ex05_search_2d_matrix"
A = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]]
B = [[1, 4, 7, 11, 15], [2, 5, 8, 12, 19], [3, 6, 9, 16, 22],
     [10, 13, 14, 17, 24], [18, 21, 23, 26, 30]]


def test_examples(load):
    m = load(NAME)
    assert m.solve(A, 3) is True
    assert m.search_staircase([[1, 4, 7], [2, 5, 8], [3, 6, 9]], 10) is False
    assert m.kth_smallest([[1, 5, 9], [10, 11, 13], [12, 13, 15]], 8) == 13


@pytest.mark.parametrize("target", [1, 60, 13, 0, 61, 16, 23])
def test_fully_sorted(load, target):
    m = load(NAME)
    assert m.solve(A, target) == m.brute_force(A, target)


@pytest.mark.parametrize("matrix", [[], [[]], [[5]], [[1, 2, 3]], [[1], [2], [3]]])
def test_degenerate_shapes(load, matrix):
    m = load(NAME)
    for t in (0, 2, 5):
        assert m.solve(matrix, t) == m.brute_force(matrix, t)
        assert m.search_staircase(matrix, t) == m.brute_force(matrix, t)


def test_staircase_every_value_and_gaps(load):
    m = load(NAME)
    for t in range(0, 32):
        assert m.search_staircase(B, t) == m.brute_force(B, t)


def test_kth_smallest_random(load):
    m = load(NAME)
    rng = random.Random(1105)
    for _ in range(100):
        r, c = rng.randint(1, 4), rng.randint(1, 4)
        grid = [[0] * c for _ in range(r)]
        for i in range(r):          # build a row- and column-sorted matrix
            for j in range(c):
                grid[i][j] = max(grid[i - 1][j] if i else 0, grid[i][j - 1] if j else 0) \
                    + rng.randint(0, 3)
        flat = sorted(x for row in grid for x in row)
        for k in range(1, len(flat) + 1):
            assert m.kth_smallest(grid, k) == flat[k - 1] == m.kth_smallest_heap(grid, k)


def test_wrong_flatten_search_misses(load):
    m = load(NAME)
    assert m.wrong_flatten_search([[1, 4], [2, 5]], 2) is False
    assert m.search_staircase([[1, 4], [2, 5]], 2) is True
