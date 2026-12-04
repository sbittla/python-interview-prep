import random

import pytest

NAME = "ex029_three_sum_closest"


def test_examples(load):
    m = load(NAME)
    assert m.solve([-1, 2, 1, -4], 1) == 2
    assert m.solve([0, 0, 0], 1) == 0
    assert m.solve([1, 2, 4, 8], 10) == 11


@pytest.mark.parametrize("nums, target, expected", [
    ([4, 5, 6, 2], 10, 11),          # triple sums: 15, 11, 12, 13
    ([1, 2, 3, 7], 9, 10),           # triple sums: 6, 10, 11, 12
    ([1, 1, 1, 0], -100, 2),
    ([-5, -4, -3, -2], -6, -9),
    ([0, 2, 4, 6], 7, 6),            # tie: 6 and 8 are both 1 away -> smaller
    ([3, 3, 3], 9, 9),
])
def test_edge_cases(load, nums, target, expected):
    m = load(NAME)
    assert m.solve(nums, target) == expected
    assert m.minimal(nums, target) == expected
    assert m.brute_force(nums, target) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(29)
    for _ in range(300):
        nums = [rng.randint(-15, 15) for _ in range(rng.randint(3, 10))]
        target = rng.randint(-50, 50)
        expected = m.brute_force(nums, target)
        assert m.solve(nums, target) == expected
        assert m.minimal(nums, target) == expected
        assert m.sort_and_bisect(nums, target) == expected
