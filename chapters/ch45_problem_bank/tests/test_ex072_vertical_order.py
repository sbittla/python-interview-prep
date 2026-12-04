import random

import pytest

NAME = "ex072_vertical_order"


def test_examples(load):
    m = load(NAME)
    assert m.solve(m.build_tree([3, 9, 20, None, None, 15, 7])) == [[9], [3, 15], [20], [7]]
    assert m.solve(m.build_tree([1, 2, 3, 4, 5, 6, 7])) == [[4], [2], [1, 5, 6], [3], [7]]
    assert m.solve(m.build_tree([])) == []


@pytest.mark.parametrize("values, expected", [
    ([1], [[1]]),
    ([1, 2, None, 3, None, 4], [[4], [3], [2], [1]]),
    ([3, 9, 8, 4, 0, 1, 7, None, None, None, 2, 5], [[4], [9, 5], [3, 0, 1], [8, 2], [7]]),
])
def test_edge_cases(load, values, expected):
    m = load(NAME)
    root = m.build_tree(values)
    assert m.solve(root) == expected
    assert m.minimal(root) == expected
    assert m.brute_force(root) == expected


def test_deep_left_node_comes_after_shallow(load):
    m = load(NAME)
    # Column 0 holds the root, then a deep node reached through the left subtree first in DFS.
    root = m.build_tree([1, 2, 3, None, 4, 5])
    assert m.solve(root) == [[2], [1, 4, 5], [3]]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(72)
    for _ in range(800):
        n = rng.randint(0, 30)
        values = [rng.randint(0, 5) if i == 0 or rng.random() < 0.7 else None for i in range(n)]
        root = m.build_tree(values)
        expected = m.brute_force(root)
        assert m.solve(root) == expected
        assert m.minimal(root) == expected
