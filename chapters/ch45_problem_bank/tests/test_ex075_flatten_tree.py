import random

import pytest

NAME = "ex075_flatten_tree"


def test_examples(load):
    m = load(NAME)
    assert m.flattened([1, 2, 5, 3, 4, None, 6]) == [1, 2, 3, 4, 5, 6]
    assert m.flattened([]) == []
    assert m.flattened([0, 1]) == [0, 1]


@pytest.mark.parametrize("values, expected", [
    ([1, None, 2, None, 3], [1, 2, 3]),
    ([1, 2, 3, 4, 5, 6, 7], [1, 2, 4, 5, 3, 6, 7]),
    ([7], [7]),
])
def test_edge_cases(load, values, expected):
    m = load(NAME)
    assert m.flattened(values) == expected
    assert m.flattened(values, m.minimal) == expected
    assert m.flattened(values, m.brute_force) == expected


def test_reuses_nodes_and_deep_chain(load):
    m = load(NAME)
    root = node = m.TreeNode(0)
    nodes = [root]
    for i in range(1, 10_000):
        node.left = m.TreeNode(i)
        node = node.left
        nodes.append(node)
    m.solve(root)
    walk, cur = [], root
    while cur:
        walk.append(cur)
        cur = cur.right
    assert all(a is b for a, b in zip(walk, nodes)) and len(walk) == 10_000


def test_random_matches_preorder(load):
    m = load(NAME)
    rng = random.Random(75)
    for _ in range(600):
        n = rng.randint(0, 25)
        values = [rng.randint(0, 9) if i == 0 or rng.random() < 0.7 else None for i in range(n)]
        expected = m.preorder(m.build_tree(values))
        assert m.flattened(values) == expected
        assert m.flattened(values, m.minimal) == expected
        assert m.flattened(values, m.brute_force) == expected
