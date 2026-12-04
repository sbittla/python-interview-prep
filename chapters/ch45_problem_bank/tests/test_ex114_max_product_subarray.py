import random

import pytest

NAME = "ex114_max_product_subarray"


def test_examples(load):
    m = load(NAME)
    assert m.solve([2, 3, -2, 4]) == 6
    assert m.solve([-2, 0, -1]) == 0
    assert m.solve([-2, 3, -4]) == 24


@pytest.mark.parametrize("nums, expected", [
    ([-3], -3), ([0], 0), ([-1, -1], 1), ([2, -5, -2, -4, 3], 24), ([-2, -3, 0, -2, -40], 80), ([0, 2], 2),
])
def test_edge_cases(load, nums, expected):
    m = load(NAME)
    assert m.solve(nums) == expected
    assert m.minimal(nums) == expected


def test_long_input_iterative(load):
    m = load(NAME)
    nums = [2] * 20_000
    assert m.solve(nums) == 2 ** 20_000


def test_random_matches_all_rungs(load):
    m = load(NAME)
    rng = random.Random(114)
    for _ in range(300):
        nums = [rng.randint(-10, 10) for _ in range(rng.randint(1, 12))]
        expected = m.brute_force(nums)
        assert m.memoised(nums) == expected
        assert m.tabulated(nums) == expected
        assert m.solve(nums) == expected
        assert m.minimal(nums) == expected
