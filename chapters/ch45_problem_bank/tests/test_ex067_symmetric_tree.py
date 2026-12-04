import random

import pytest

NAME = "ex067_symmetric_tree"


def test_examples(load):
    m = load(NAME)
    assert m.solve(m.build_tree([1, 2, 2, 3, 4, 4, 3])) is True
    assert m.solve(m.build_tree([1, 2, 2, None, 3, None, 3])) is False
    assert m.solve(m.build_tree([])) is True


@pytest.mark.parametrize("values, expected", [
    ([7], True),
    ([1, 2, 2, 3, None, None, 3], True),
    ([1, 2, 3], False),
    ([1, 2, 2, 2, None, 2], False),
    ([1, None, 2], False),
])
def test_edge_cases(load, values, expected):
    m = load(NAME)
    root = m.build_tree(values)
    assert m.solve(root) is expected
    assert m.minimal(root) is expected
    assert m.recursive(root) is expected


def test_deep_tree(load):
    m = load(NAME)
    assert m.solve(m.deep_v(50_000)) is True


def _mirror_copy(m, node):
    if node is None:
        return None
    return m.TreeNode(node.val, _mirror_copy(m, node.right), _mirror_copy(m, node.left))


def _random_tree(m, rng, depth):
    if depth == 0 or rng.random() < 0.25:
        return None
    return m.TreeNode(rng.randint(0, 2), _random_tree(m, rng, depth - 1), _random_tree(m, rng, depth - 1))


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(67)
    for _ in range(800):
        half = _random_tree(m, rng, 4)
        if rng.random() < 0.5:   # build a genuinely symmetric tree half the time
            root = m.TreeNode(9, half, _mirror_copy(m, half))
        else:
            root = m.TreeNode(9, half, _random_tree(m, rng, 4))
        expected = m.brute_force(root)
        assert m.solve(root) == expected
        assert m.minimal(root) == expected
        assert m.recursive(root) == expected
