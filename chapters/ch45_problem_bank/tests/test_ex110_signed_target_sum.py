import random

import pytest

NAME = "ex110_signed_target_sum"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 1, 1, 1, 1], 3) == 5
    assert m.solve([1], 1) == 1
    assert m.solve([0, 0, 1], 1) == 4


@pytest.mark.parametrize("nums, target, expected", [
    ([1, 2, 3], 7, 0), ([1, 2, 3], -6, 1), ([2, 3], 0, 0), ([0] * 5, 0, 32), ([1000], -1000, 1), ([5], 1001, 0),
])
def test_edge_cases(load, nums, target, expected):
    m = load(NAME)
    assert m.solve(nums, target) == expected
    assert m.tabulated(nums, target) == expected
    assert m.minimal(nums, target) == expected


def test_random_matches_all_rungs(load):
    m = load(NAME)
    rng = random.Random(110)
    for _ in range(200):
        nums = [rng.randint(0, 8) for _ in range(rng.randint(1, 12))]
        target = rng.randint(-20, 20)
        expected = m.brute_force(nums, target)
        assert m.memoised(nums, target) == expected
        assert m.tabulated(nums, target) == expected
        assert m.solve(nums, target) == expected
        assert m.minimal(nums, target) == expected
