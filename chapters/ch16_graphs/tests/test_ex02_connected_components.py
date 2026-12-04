import random

import pytest


@pytest.mark.parametrize("n, edges, expected", [
    (5, [(0, 1), (1, 2), (3, 4)], [[0, 1, 2], [3, 4]]),
    (3, [], [[0], [1], [2]]),
    (0, [], []),
    (1, [(0, 0)], [[0]]),                          # self-loop
    (3, [(0, 1), (0, 1), (1, 0)], [[0, 1], [2]]),  # duplicate edges
    (4, [(3, 0)], [[0, 3], [1], [2]]),             # sorted by smallest member
])
def test_cases(load, n, edges, expected):
    m = load("ex02_connected_components")
    assert m.solve(n, edges) == expected
    assert m.count_components(n, edges) == len(expected)


def test_all_rungs_agree_random(load):
    m = load("ex02_connected_components")
    rng = random.Random(1602)
    for _ in range(300):
        n = rng.randint(0, 12)
        edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 12))] if n else []
        expected = m.brute_force(n, edges)
        assert m.solve(n, edges) == expected
        assert m.dfs_recursive(n, edges) == expected


def test_long_path_iterative(load):
    m = load("ex02_connected_components")
    n = 50_000                                   # far beyond the recursion limit
    assert m.count_components(n, [(i, i + 1) for i in range(n - 1)]) == 1
