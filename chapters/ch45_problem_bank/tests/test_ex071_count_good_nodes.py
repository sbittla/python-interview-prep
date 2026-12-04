import random

import pytest

NAME = "ex071_count_good_nodes"


def test_examples(load):
    m = load(NAME)
    assert m.solve(m.build_tree([3, 1, 4, 3, None, 1, 5])) == 4
    assert m.solve(m.build_tree([3, 3, None, 4, 2])) == 3
    assert m.solve(m.build_tree([])) == 0


@pytest.mark.parametrize("values, expected", [
    ([1], 1),
    ([-5, -6, -4], 2),
    ([2, None, 4, 10, 8, None, None, 4], 4),
    ([5, 5, 5], 3),
])
def test_edge_cases(load, values, expected):
    m = load(NAME)
    root = m.build_tree(values)
    assert m.solve(root) == expected
    assert m.minimal(root) == expected
    assert m.brute_force(root) == expected


def test_deep_chain(load):
    m = load(NAME)
    root = node = m.TreeNode(0)
    for i in range(1, 100_000):
        node.right = m.TreeNode(i % 7)
        node = node.right
    assert m.solve(root) == 1 + sum(1 for i in range(1, 100_000) if i % 7 == 6 or i < 7)


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(71)
    for _ in range(800):
        n = rng.randint(0, 25)
        values = [rng.randint(-3, 3) if i == 0 or rng.random() < 0.75 else None for i in range(n)]
        root = m.build_tree(values)
        expected = m.brute_force(root)
        assert m.solve(root) == expected
        assert m.minimal(root) == expected
