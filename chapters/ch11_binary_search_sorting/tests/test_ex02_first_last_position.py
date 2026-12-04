import random
from bisect import bisect_left, bisect_right

import pytest

NAME = "ex02_first_last_position"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 2, 2, 2, 5, 7], 2) == [1, 3]
    assert m.solve([1, 2, 2, 2, 5, 7], 4) == [-1, -1]
    assert (m.lower_bound([1, 2, 2, 2, 5, 7], 4), m.upper_bound([1, 2, 2, 2, 5, 7], 2)) == (4, 4)


@pytest.mark.parametrize("nums, target, expected", [
    ([], 3, [-1, -1]), ([3], 3, [0, 0]), ([3, 3, 3, 3], 3, [0, 3]), ([1, 2], 0, [-1, -1]),
    ([1, 2], 3, [-1, -1]), ([1, 1, 2], 1, [0, 1]), ([1, 2, 2], 2, [1, 2]),
])
def test_edge_cases(load, nums, target, expected):
    m = load(NAME)
    assert m.solve(nums, target) == expected
    assert m.solve_bisect(nums, target) == expected
    assert m.expand_from_hit(nums, target) == expected


def test_bounds_match_bisect_random(load):
    m = load(NAME)
    rng = random.Random(1102)
    for _ in range(400):
        nums = sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 15)))
        x = rng.randint(-7, 7)
        assert m.lower_bound(nums, x) == bisect_left(nums, x)
        assert m.upper_bound(nums, x) == bisect_right(nums, x)
        assert m.solve(nums, x) == m.brute_force(nums, x)
        assert m.count_occurrences(nums, x) == nums.count(x)


def test_floor_ceiling(load):
    m = load(NAME)
    nums = [1, 2, 2, 2, 5, 7, 7, 9]
    assert m.floor_ceiling(nums, 6) == (5, 7)
    assert m.floor_ceiling(nums, 7) == (7, 7)
    assert m.floor_ceiling(nums, 0) == (None, 1)
    assert m.floor_ceiling(nums, 10) == (9, None)


def test_wrong_no_bounds_check_raises(load):
    with pytest.raises(IndexError):
        load(NAME).wrong_no_bounds_check([1, 2, 3], 10)
