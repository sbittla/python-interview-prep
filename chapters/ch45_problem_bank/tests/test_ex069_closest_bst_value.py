import random

import pytest

NAME = "ex069_closest_bst_value"


def test_examples(load):
    m = load(NAME)
    root = m.build_bst([4, 2, 5, 1, 3])
    assert m.solve(root, 3.7) == 4
    assert m.solve(root, 3.5) == 3
    assert m.solve(m.build_bst([1]), -100) == 1


@pytest.mark.parametrize("target, expected", [(4, 4), (100, 5), (1.5, 1), (4.5, 4), (0, 1), (2.49, 2)])
def test_edge_cases(load, target, expected):
    m = load(NAME)
    root = m.build_bst([4, 2, 5, 1, 3])
    assert m.solve(root, target) == expected
    assert m.minimal(root, target) == expected


def test_unbalanced_chain(load):
    m = load(NAME)
    chain = m.build_bst(list(range(0, 20_000, 2)))
    assert m.solve(chain, 7777.3) == 7778
    assert m.solve(chain, 7777) == 7776


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(69)
    for _ in range(800):
        keys = rng.sample(range(-30, 30), rng.randint(1, 15))
        root = m.build_bst(keys)
        target = rng.choice([rng.randint(-35, 35), rng.randint(-70, 70) / 2, rng.uniform(-35, 35)])
        expected = m.brute_force(root, target)
        assert m.solve(root, target) == expected
        assert m.minimal(root, target) == expected
