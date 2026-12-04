import random

import pytest

NAME = "ex064_sum_subarray_ranges"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 2, 3]) == 4
    assert m.solve([1, 3, 3]) == 4
    assert m.solve([4, -2, -3, 4, 1]) == 59


@pytest.mark.parametrize("nums, expected", [([], 0), ([5], 0), ([2, 2, 2], 0), ([1, 5], 4)])
def test_edge_cases(load, nums, expected):
    m = load(NAME)
    assert m.solve(nums) == expected
    assert m.minimal(nums) == expected


def test_sum_of_minimums_with_ties(load):
    m = load(NAME)
    assert m.sum_of_minimums([3, 1, 2, 4]) == 17
    assert m.sum_of_minimums([2, 2]) == 6


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(64)
    for _ in range(500):
        nums = [rng.randint(-4, 4) for _ in range(rng.randint(0, 15))]
        expected = m.brute_force(nums)
        assert m.solve(nums) == expected
        assert m.minimal(nums) == expected
        mins = sum(min(nums[i:j + 1]) for i in range(len(nums)) for j in range(i, len(nums)))
        assert m.sum_of_minimums(nums) == mins
