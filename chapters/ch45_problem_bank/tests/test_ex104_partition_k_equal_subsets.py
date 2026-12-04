import random

import pytest

NAME = "ex104_partition_k_equal_subsets"


def test_examples(load):
    m = load(NAME)
    assert m.solve([4, 3, 2, 3, 5, 2, 1], 4) is True
    assert m.solve([1, 2, 3, 4], 3) is False
    assert m.solve([2, 2, 2, 2, 3, 4, 5], 4) is False


@pytest.mark.parametrize("nums, k, expected", [
    ([7], 1, True), ([5, 5, 5, 5], 4, True), ([5, 5, 5, 6], 4, False), ([1, 1, 4], 2, False),
    ([3, 3, 2, 2, 2, 2], 2, True), ([10, 10, 10, 7, 7, 7, 7, 7, 7, 6, 6, 6], 3, True),
    ([3] * 8 + [5] * 8, 8, True), ([3] * 8 + [5] * 8, 3, False),
])
def test_edge_cases(load, nums, k, expected):
    m = load(NAME)
    assert m.solve(nums, k) is expected
    assert m.backtracking(nums, k) is expected
    assert m.minimal(nums, k) is expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(104)
    for _ in range(200):
        nums = [rng.randint(1, 6) for _ in range(rng.randint(1, 7))]
        k = rng.randint(1, min(4, len(nums)))
        expected = m.brute_force(nums, k)
        assert m.solve(nums, k) == expected
        assert m.backtracking(nums, k) == expected
        assert m.minimal(nums, k) == expected
