import random

import pytest

NAME = "ex076_tree_cameras"


def test_examples(load):
    m = load(NAME)
    assert m.solve(m.build_tree([0, 0, None, 0, 0])) == 1
    assert m.solve(m.build_tree([0, 0, None, 0, None, 0, None, None, 0])) == 2
    assert m.solve(m.build_tree([0])) == 1


@pytest.mark.parametrize("values, expected", [
    ([0, 0, 0], 1),
    ([0, 0, 0, 0, 0, 0, 0], 2),
    ([0, 0], 1),
])
def test_edge_cases(load, values, expected):
    m = load(NAME)
    root = m.build_tree(values)
    assert m.solve(root) == expected
    assert m.minimal(root) == expected
    assert m.tree_dp(root) == expected
    assert m.brute_force(root) == expected


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 6, 7, 100_000])
def test_chains(load, n):
    m = load(NAME)
    assert m.solve(m.chain(n)) == -(-n // 3)


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(76)
    for _ in range(300):
        n = rng.randint(1, 14)
        values = [0 if i == 0 or rng.random() < 0.7 else None for i in range(n)]
        root = m.build_tree(values)
        expected = m.brute_force(root)
        assert m.solve(root) == expected
        assert m.minimal(root) == expected
        assert m.tree_dp(root) == expected
