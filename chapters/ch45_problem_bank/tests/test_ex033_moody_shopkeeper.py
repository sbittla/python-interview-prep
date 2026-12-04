import random

import pytest

NAME = "ex033_moody_shopkeeper"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 0, 1, 2, 1, 1, 7, 5], [0, 1, 0, 1, 0, 1, 0, 1], 3) == (16, 5)
    assert m.solve([1], [0], 1) == (1, 0)
    assert m.solve([4, 10, 10], [1, 1, 0], 2) == (24, 0)


@pytest.mark.parametrize("customers, grumpy, calm, expected", [
    ([3, 5, 2], [1, 1, 1], 0, (0, 0)),          # calm == 0
    ([3, 5, 2], [1, 0, 1], 9, (10, 0)),         # calm > n
    ([2, 2, 2, 2], [0, 0, 0, 0], 2, (8, 0)),    # never grumpy
    ([5, 1, 1, 5], [1, 0, 0, 1], 1, (7, 0)),    # tie -> earliest start
    ([0, 0], [1, 1], 1, (0, 0)),
])
def test_edge_cases(load, customers, grumpy, calm, expected):
    m = load(NAME)
    assert m.solve(customers, grumpy, calm) == expected
    assert m.minimal(customers, grumpy, calm) == expected
    assert m.prefix_gain(customers, grumpy, calm) == expected


def test_large_input(load):
    m = load(NAME)
    n = 100_000
    customers = [i % 7 for i in range(n)]
    grumpy = [1 if i % 3 == 0 else 0 for i in range(n)]
    assert m.solve(customers, grumpy, 500) == m.minimal(customers, grumpy, 500)


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(33)
    for _ in range(400):
        n = rng.randint(1, 12)
        customers = [rng.randint(0, 6) for _ in range(n)]
        grumpy = [rng.randint(0, 1) for _ in range(n)]
        calm = rng.randint(0, 14)
        expected = m.brute_force(customers, grumpy, calm)
        assert m.solve(customers, grumpy, calm) == expected
        assert m.minimal(customers, grumpy, calm) == expected
        assert m.prefix_gain(customers, grumpy, calm) == expected
