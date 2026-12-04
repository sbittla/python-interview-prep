import random

import pytest

NAME = "ex011_set_matrix_zeroes"


def run(fn, g):
    a = [r[:] for r in g]
    assert fn(a) is None
    return a


def test_examples(load):
    m = load(NAME)
    assert run(m.solve, [[1, 1, 1], [1, 0, 1], [1, 1, 1]]) == [[1, 0, 1], [0, 0, 0], [1, 0, 1]]
    assert run(m.solve, [[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]]) == [[0, 0, 0, 0], [0, 4, 5, 0], [0, 3, 1, 0]]


@pytest.mark.parametrize("g, expected", [
    ([[5]], [[5]]), ([[0]], [[0]]), ([[1, 0, 3]], [[0, 0, 0]]), ([[1], [0], [2]], [[0], [0], [0]]),
    ([[1, 2], [3, 0]], [[1, 0], [0, 0]]), ([[0, 2], [3, 4]], [[0, 0], [0, 4]]),
    ([[1, 0], [1, 1], [0, 1]], [[0, 0], [0, 0], [0, 0]]),
])
def test_edge_cases(load, g, expected):
    m = load(NAME)
    assert run(m.solve, g) == expected
    assert run(m.minimal, g) == expected


def test_random_matches_copy_scan(load):
    m = load(NAME)
    rng = random.Random(11)
    for _ in range(400):
        rows, cols = rng.randint(1, 5), rng.randint(1, 5)
        g = [[rng.choice([0, 1, 2, 3, 4, 5]) for _ in range(cols)] for _ in range(rows)]
        expected = run(m.copy_scan, g)
        assert run(m.with_sets, g) == expected
        assert run(m.solve, g) == expected
        assert run(m.minimal, g) == expected
