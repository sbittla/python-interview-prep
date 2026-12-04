import random

import pytest

NAME = "ex070_subtree_of_another"


def test_examples(load):
    m = load(NAME)
    t = m.build_tree
    assert m.solve(t([3, 4, 5, 1, 2]), t([4, 1, 2])) is True
    assert m.solve(t([3, 4, 5, 1, 2, None, None, None, None, 0]), t([4, 1, 2])) is False
    assert m.solve(t([12]), t([2])) is False


@pytest.mark.parametrize("big, small, expected", [
    ([1, 1], [1], True),
    ([], [], True),
    ([], [1], False),
    ([1, 2, 3], [], True),
    ([-1, -2, None, -3], [-2, -3], True),
    ([1, 2], [1, None, 2], False),
    ([2, 12], [2], False),
])
def test_edge_cases(load, big, small, expected):
    m = load(NAME)
    b, s = m.build_tree(big), m.build_tree(small)
    assert m.solve(b, s) is expected
    assert m.minimal(b, s) is expected
    assert m.brute_force(b, s) is expected


def _random_tree(m, rng, depth):
    if depth == 0 or rng.random() < 0.3:
        return None
    return m.TreeNode(rng.randint(0, 2), _random_tree(m, rng, depth - 1), _random_tree(m, rng, depth - 1))


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(70)
    for _ in range(800):
        big, small = _random_tree(m, rng, 5), _random_tree(m, rng, 3)
        expected = m.brute_force(big, small)
        assert m.solve(big, small) == expected
        assert m.minimal(big, small) == expected
