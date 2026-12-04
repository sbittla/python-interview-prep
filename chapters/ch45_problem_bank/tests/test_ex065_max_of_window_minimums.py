import random

import pytest

NAME = "ex065_max_of_window_minimums"


def test_examples(load):
    m = load(NAME)
    assert m.solve([10, 20, 30, 50, 10, 70, 30]) == [70, 30, 20, 10, 10, 10, 10]
    assert m.solve([1, 2, 3]) == [3, 2, 1]
    assert m.solve([]) == []


@pytest.mark.parametrize("nums, expected", [
    ([5], [5]),
    ([3, 2, 1], [3, 2, 1]),
    ([4, 4, 4], [4, 4, 4]),
    ([2, -1, 3, -1, 5], [5, -1, -1, -1, -1]),
    ([1, 3, 1], [3, 1, 1]),
])
def test_edge_cases(load, nums, expected):
    m = load(NAME)
    assert m.solve(nums) == expected
    assert m.minimal(nums) == expected
    assert m.per_size_deque(nums) == expected


def test_increasing_list(load):
    m = load(NAME)
    nums = list(range(1000))
    assert m.solve(nums) == [nums[1000 - w] for w in range(1, 1001)]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(65)
    for _ in range(800):
        nums = [rng.randint(-4, 4) for _ in range(rng.randint(0, 14))]
        expected = m.brute_force(nums)
        assert m.solve(nums) == expected
        assert m.minimal(nums) == expected
        assert m.per_size_deque(nums) == expected
