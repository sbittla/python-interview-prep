import random

import pytest

NAME = "ex068_min_depth"


def test_examples(load):
    m = load(NAME)
    assert m.solve(m.build_tree([3, 9, 20, None, None, 15, 7])) == 2
    assert m.solve(m.build_tree([2, None, 3, None, 4])) == 3
    assert m.solve(m.build_tree([])) == 0


@pytest.mark.parametrize("values, expected", [
    ([1], 1),
    ([1, 2], 2),                                  # one-child root is not a leaf
    ([1, 2, 3, 4, 5, None, None, 6], 2),
    ([1, 2, 3, 4, None, None, 5], 3),
])
def test_edge_cases(load, values, expected):
    m = load(NAME)
    root = m.build_tree(values)
    assert m.solve(root) == expected
    assert m.minimal(root) == expected
    assert m.brute_force(root) == expected


def test_long_chain(load):
    m = load(NAME)
    assert m.solve(m.chain(100_000)) == 100_000
    assert m.solve(m.TreeNode(0, m.TreeNode(1), m.chain(50_000))) == 2


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(68)
    for _ in range(800):
        n = rng.randint(0, 25)
        values = [rng.randint(0, 9) if i == 0 or rng.random() < 0.7 else None for i in range(n)]
        root = m.build_tree(values)
        expected = m.brute_force(root)
        assert m.solve(root) == expected
        assert m.minimal(root) == expected
