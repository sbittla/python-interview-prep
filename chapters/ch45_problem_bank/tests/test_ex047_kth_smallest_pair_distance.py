import random

import pytest

NAME = "ex047_kth_smallest_pair_distance"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 3, 1], 1) == 0
    assert m.solve([1, 1, 1], 2) == 0
    assert m.solve([1, 6, 1], 3) == 5


@pytest.mark.parametrize("nums, k, expected", [
    ([4, 9], 1, 5),
    ([9, 2, 7, 2, 5], 6, 4),
    ([9, 2, 7, 2, 5], 10, 7),
    ([0, 0, 0, 0], 6, 0),
])
def test_edge_cases(load, nums, k, expected):
    m = load(NAME)
    assert m.solve(nums, k) == expected
    assert m.minimal(nums, k) == expected
    assert m.heap_version(nums, k) == expected


def test_count_within(load):
    m = load(NAME)
    assert m.count_within([1, 1, 3], 0) == 1
    assert m.count_within([1, 1, 3], 2) == 3


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(47)
    for _ in range(300):
        nums = [rng.randint(0, 25) for _ in range(rng.randint(2, 10))]
        k = rng.randint(1, len(nums) * (len(nums) - 1) // 2)
        expected = m.brute_force(nums, k)
        assert m.solve(nums, k) == expected
        assert m.minimal(nums, k) == expected
        assert m.heap_version(nums, k) == expected
