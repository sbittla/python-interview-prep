import random

import pytest

NAME = "ex078_max_sum_bst"


def test_examples(load):
    m = load(NAME)
    t = m.build_tree
    assert m.solve(t([1, 4, 3, 2, 4, 2, 5, None, None, None, None, None, None, 4, 6])) == 20
    assert m.solve(t([4, 3, None, 1, 2])) == 2
    assert m.solve(t([-4, -2, -5])) == 0


@pytest.mark.parametrize("values, expected", [
    ([2, 1, 3], 6),
    ([5, 4, 8, 3, None, 6, 3], 7),    # 4-3 (7) and the leaves; 8's subtree breaks on the right 3
    ([1, None, 10, -5, 20], 25),      # 10 -> (-5, 20) is a BST but 1 is not above -5
    ([3, 3, 3], 3),                   # duplicates are not allowed: only single leaves count
    ([-1], 0),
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
    for i in range(1, 40_000):
        node.right = m.TreeNode(i)
        node = node.right
    assert m.solve(root) == sum(range(40_000))


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(78)
    for _ in range(800):
        n = rng.randint(1, 20)
        values = [rng.randint(-6, 6) if i == 0 or rng.random() < 0.75 else None for i in range(n)]
        root = m.build_tree(values)
        expected = m.brute_force(root)
        assert m.solve(root) == expected
        assert m.minimal(root) == expected
