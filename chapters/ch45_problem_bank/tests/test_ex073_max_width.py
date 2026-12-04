import random

import pytest

NAME = "ex073_max_width"


def test_examples(load):
    m = load(NAME)
    assert m.solve(m.build_tree([1, 3, 2, 5, 3, None, 9])) == 4
    assert m.solve(m.build_tree([1, 3, 2, 5, None, None, 9, 6, None, 7])) == 7
    assert m.solve(m.build_tree([1, 3, None, 5, 3])) == 2


@pytest.mark.parametrize("values, expected", [([], 0), ([1], 1), ([1, 2, 3, 4, 5, 6, 7], 4),
                                              ([1, 2, None, 3, None, 4], 1)])
def test_edge_cases(load, values, expected):
    m = load(NAME)
    root = m.build_tree(values)
    assert m.solve(root) == expected
    assert m.minimal(root) == expected
    assert m.brute_force(root) == expected


def test_outward_chains(load):
    m = load(NAME)
    assert m.solve(m.zigzag(1000)) == 2 ** 1001


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(73)
    for _ in range(800):
        n = rng.randint(0, 30)
        values = [1 if i == 0 or rng.random() < 0.65 else None for i in range(n)]
        root = m.build_tree(values)
        expected = m.brute_force(root)
        assert m.solve(root) == expected
        assert m.minimal(root) == expected
