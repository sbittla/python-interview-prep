import random

import pytest

NAME = "ex118_paint_houses_k_colours"


def test_examples(load):
    m = load(NAME)
    assert m.solve([[1, 5, 3], [2, 9, 4]]) == 5
    assert m.solve([[8]]) == 8
    assert m.solve([[1], [2]]) == -1


@pytest.mark.parametrize("costs, expected", [
    ([], 0), ([[1, 1], [1, 1], [1, 1]], 3), ([[17, 2, 17], [16, 16, 5], [14, 3, 19]], 10),
    ([[5, 5, 9], [1, 9, 9], [5, 5, 9]], 11), ([[3], [4], [5]], -1), ([[1, 100], [1, 100]], 101),
])
def test_edge_cases(load, costs, expected):
    m = load(NAME)
    assert m.solve(costs) == expected
    assert m.minimal(costs) == expected


def test_random_matches_all_rungs(load):
    m = load(NAME)
    rng = random.Random(118)
    for _ in range(200):
        n, k = rng.randint(0, 5), rng.randint(1, 4)
        costs = [[rng.randint(0, 6) for _ in range(k)] for _ in range(n)]  # small values force ties
        expected = m.brute_force(costs)
        assert m.memoised(costs) == expected
        assert m.tabulated(costs) == expected
        assert m.solve(costs) == expected
        assert m.minimal(costs) == expected
