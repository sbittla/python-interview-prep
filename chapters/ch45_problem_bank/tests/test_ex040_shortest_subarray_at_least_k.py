import random

import pytest

NAME = "ex040_shortest_subarray_at_least_k"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1], 1) == 1
    assert m.solve([1, 2], 4) == -1
    assert m.solve([2, -1, 2], 3) == 3


@pytest.mark.parametrize("nums, k, expected", [
    ([84, -37, 32, 40, 95], 167, 3),
    ([-1, -2], 1, -1),
    ([], 1, -1),
    ([1, -5, 3, 3], 6, 2),
    ([10], 3, 1),
])
def test_edge_cases(load, nums, k, expected):
    m = load(NAME)
    assert m.solve(nums, k) == expected
    assert m.minimal(nums, k) == expected


def test_plain_window_is_wrong_with_negatives(load):
    m = load(NAME)
    assert m.wrong_plain_window([84, -37, 32, 40, 95], 167) != 3


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(40)
    for _ in range(400):
        nums = [rng.randint(-8, 10) for _ in range(rng.randint(0, 12))]
        k = rng.randint(1, 25)
        expected = m.brute_force(nums, k)
        assert m.solve(nums, k) == expected
        assert m.minimal(nums, k) == expected
