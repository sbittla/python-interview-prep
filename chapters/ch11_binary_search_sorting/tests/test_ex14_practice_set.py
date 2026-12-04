import math
import random

import pytest

NAME = "ex14_practice_set"


def test_examples(load):
    m = load(NAME)
    assert m.find_peak([1, 2, 3, 1]) == 2
    assert m.int_sqrt(8) == 2
    assert m.find_duplicate([1, 3, 4, 2, 2]) == 2
    assert m.solve([1, 3], [2]) == 2.0
    assert m.solve([1, 2], [3, 4]) == 2.5


@pytest.mark.parametrize("nums", [[5], [1, 2], [2, 1], [3, 2, 1], [1, 2, 3], [1, 2, 1, 3, 5, 6, 4]])
def test_peak_is_a_peak(load, nums):
    i = load(NAME).find_peak(nums)
    get = lambda j: nums[j] if 0 <= j < len(nums) else -math.inf
    assert get(i) > get(i - 1) and get(i) > get(i + 1)


def test_int_sqrt(load):
    m = load(NAME)
    for x in list(range(0, 200)) + [10**12, 10**12 - 1, 2**62]:
        assert m.int_sqrt(x) == math.isqrt(x)


@pytest.mark.parametrize("nums, expected", [
    ([1, 1], 1), ([2, 2, 2, 2, 2], 2), ([3, 1, 3, 4, 2], 3), ([1, 4, 4, 2, 4], 4),
])
def test_find_duplicate(load, nums, expected):
    m = load(NAME)
    copy = list(nums)
    assert m.find_duplicate(nums) == expected
    assert nums == copy


@pytest.mark.parametrize("a, b, expected", [
    ([], [1], 1.0), ([2], [], 2.0), ([0, 0], [0, 0], 0.0), ([1, 2, 3], [4, 5, 6, 7, 8], 4.5),
    ([-5, 3, 6, 12, 15], [-12, -10, -6, -3, 4, 10], 3.0), ([1], [1], 1.0),
])
def test_median_edges(load, a, b, expected):
    m = load(NAME)
    assert m.solve(a, b) == expected == m.solve(b, a)


def test_median_random_rungs_agree(load):
    m = load(NAME)
    rng = random.Random(1119)
    for _ in range(400):
        a = sorted(rng.randint(-9, 9) for _ in range(rng.randint(0, 6)))
        b = sorted(rng.randint(-9, 9) for _ in range(rng.randint(0 if a else 1, 6)))
        expected = m.brute_force(a, b)
        assert m.solve(a, b) == expected
        assert m.median_two_pointers(a, b) == expected
        assert m.median_by_counting(a, b) == expected
