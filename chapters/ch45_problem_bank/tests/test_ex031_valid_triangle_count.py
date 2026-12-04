import random

import pytest

NAME = "ex031_valid_triangle_count"


def test_examples(load):
    m = load(NAME)
    assert m.solve([2, 2, 3, 4]) == 3
    assert m.solve([4, 2, 3, 4]) == 4
    assert m.solve([1, 1, 2]) == 0


@pytest.mark.parametrize("nums, expected", [
    ([], 0),
    ([7, 1], 0),
    ([0, 1, 1, 1], 1),
    ([5, 5, 5, 5], 4),
    ([0, 0, 0], 0),
])
def test_edge_cases(load, nums, expected):
    m = load(NAME)
    assert m.solve(nums) == expected
    assert m.minimal(nums) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(31)
    for _ in range(300):
        nums = [rng.randint(0, 12) for _ in range(rng.randint(0, 12))]
        expected = m.brute_force(nums)
        assert m.solve(nums) == expected
        assert m.minimal(nums) == expected
        assert m.sort_and_bisect(nums) == expected
