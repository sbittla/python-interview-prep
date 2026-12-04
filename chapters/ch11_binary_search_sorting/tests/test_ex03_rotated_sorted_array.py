import random

import pytest

NAME = "ex03_rotated_sorted_array"


def test_examples(load):
    m = load(NAME)
    assert m.find_min([4, 5, 6, 7, 0, 1, 2]) == 0
    assert m.solve([4, 5, 6, 7, 0, 1, 2], 0) == 4
    assert m.solve([4, 5, 6, 7, 0, 1, 2], 3) == -1


@pytest.mark.parametrize("nums, expected_min, expected_index", [
    ([1], 1, 0), ([2, 1], 1, 1), ([1, 2], 1, 0), ([1, 2, 3, 4, 5], 1, 0), ([5, 1, 2, 3, 4], 1, 1),
    ([2, 3, 4, 5, 1], 1, 4),
])
def test_find_min_edge_cases(load, nums, expected_min, expected_index):
    m = load(NAME)
    assert m.find_min(nums) == expected_min
    assert m.find_min_index(nums) == expected_index


@pytest.mark.parametrize("nums, target, expected", [
    ([], 5, -1), ([1], 1, 0), ([1], 0, -1), ([3, 1], 1, 1), ([3, 1], 3, 0), ([1, 3], 3, 1),
    ([5, 1, 3], 5, 0), ([5, 1, 3], 3, 2),
])
def test_search_edge_cases(load, nums, target, expected):
    m = load(NAME)
    assert m.solve(nums, target) == expected
    assert m.two_pass(nums, target) == expected


def test_random_every_rotation(load):
    m = load(NAME)
    rng = random.Random(1103)
    for _ in range(200):
        base = sorted(rng.sample(range(-30, 30), rng.randint(1, 12)))
        k = rng.randrange(len(base))
        nums = base[k:] + base[:k]
        assert m.find_min(nums) == base[0]
        for t in range(-32, 32, 3):
            assert m.solve(nums, t) == m.brute_force(nums, t) == m.two_pass(nums, t)


@pytest.mark.parametrize("nums, target, expected", [
    ([2, 5, 6, 0, 0, 1, 2], 0, True), ([2, 5, 6, 0, 0, 1, 2], 3, False),
    ([1, 1, 1, 1, 0, 1], 0, True), ([1, 0, 1, 1, 1], 0, True), ([1, 1], 2, False), ([], 1, False),
])
def test_with_duplicates(load, nums, target, expected):
    assert load(NAME).search_with_duplicates(nums, target) is expected


def test_wrong_variants_fail(load):
    m = load(NAME)
    assert m.wrong_min_vs_lo([1, 2, 3, 4, 5]) != 1
    assert m.wrong_strict_sorted_test([3, 1], 1) == -1
