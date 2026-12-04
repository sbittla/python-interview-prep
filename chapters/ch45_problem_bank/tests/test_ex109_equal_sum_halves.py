import random

import pytest

NAME = "ex109_equal_sum_halves"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 5, 11, 5]) is True
    assert m.solve([1, 2, 3, 5]) is False
    assert m.solve([2, 2]) is True


@pytest.mark.parametrize("nums, expected", [
    ([7], False), ([1, 1], True), ([3, 3, 2, 2, 2, 2], True), ([1, 2, 5], False),
    ([100] * 198 + [99, 101], True), ([1] * 199, False),
])
def test_edge_cases(load, nums, expected):
    m = load(NAME)
    assert m.solve(nums) is expected
    assert m.space_optimised(nums) is expected
    assert m.minimal(nums) is expected


def test_random_matches_all_rungs(load):
    m = load(NAME)
    rng = random.Random(109)
    for _ in range(200):
        nums = [rng.randint(1, 12) for _ in range(rng.randint(1, 12))]
        expected = m.brute_force(nums)
        assert m.memoised(nums) == expected
        assert m.tabulated(nums) == expected
        assert m.space_optimised(nums) == expected
        assert m.solve(nums) == expected
        assert m.minimal(nums) == expected
