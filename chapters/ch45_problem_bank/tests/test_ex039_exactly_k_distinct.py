import random

import pytest

NAME = "ex039_exactly_k_distinct"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 2, 1, 2, 3], 2) == 7
    assert m.solve([1, 2, 1, 3, 4], 3) == 3
    assert m.solve([5, 5, 5], 1) == 6


@pytest.mark.parametrize("nums, k, expected", [
    ([1, 2], 3, 0),
    ([], 1, 0),
    ([1, 2, 3], 3, 1),
    ([7] * 100, 1, 5050),
])
def test_edge_cases(load, nums, k, expected):
    m = load(NAME)
    assert m.solve(nums, k) == expected
    assert m.minimal(nums, k) == expected
    assert m.one_pass(nums, k) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(39)
    for _ in range(400):
        nums = [rng.randint(1, 4) for _ in range(rng.randint(0, 14))]
        k = rng.randint(1, 5)
        expected = m.brute_force(nums, k)
        assert m.solve(nums, k) == expected
        assert m.minimal(nums, k) == expected
        assert m.one_pass(nums, k) == expected
