import random

import pytest

NAME = "ex074_nodes_at_distance_k"
EXAMPLE = [3, 5, 1, 6, 2, 0, 8, None, None, 7, 4]


def test_examples(load):
    m = load(NAME)
    assert m.solve(m.build_tree(EXAMPLE), 5, 2) == [1, 4, 7]
    assert m.solve(m.build_tree([1]), 1, 3) == []
    assert m.solve(m.build_tree([1, 2, 3]), 2, 0) == [2]


@pytest.mark.parametrize("target, k, expected", [
    (5, 0, [5]), (7, 3, [3, 6]), (3, 2, [0, 2, 6, 8]), (4, 5, [0, 8]), (8, 10, []),
])
def test_edge_cases(load, target, k, expected):
    m = load(NAME)
    root = m.build_tree(EXAMPLE)
    assert m.solve(root, target, k) == expected
    assert m.minimal(root, target, k) == expected
    assert m.brute_force(root, target, k) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(74)
    for _ in range(500):
        n = rng.randint(1, 25)
        vals = rng.sample(range(100), n)
        values = [v if i == 0 or rng.random() < 0.75 else None for i, v in enumerate(vals)]
        root = m.build_tree(values)
        present = []
        stack = [root]
        while stack:
            node = stack.pop()
            present.append(node.val)
            stack += [c for c in (node.left, node.right) if c]
        target, k = rng.choice(present), rng.randint(0, 6)
        expected = m.brute_force(root, target, k)
        assert m.solve(root, target, k) == expected
        assert m.minimal(root, target, k) == expected
