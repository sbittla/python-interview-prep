import random

import pytest

NAME = "ex025_squares_of_sorted_array"


def test_examples(load):
    m = load(NAME)
    assert m.solve([-4, -1, 0, 3, 10]) == [0, 1, 9, 16, 100]
    assert m.solve([-7, -3, 2, 3, 11]) == [4, 9, 9, 49, 121]
    assert m.solve([]) == []


@pytest.mark.parametrize("nums, expected", [
    ([-5, -3, -1], [1, 9, 25]),
    ([0, 2, 4], [0, 4, 16]),
    ([-3, 3], [9, 9]),
    ([7], [49]),
    ([0, 0], [0, 0]),
])
def test_edge_cases(load, nums, expected):
    m = load(NAME)
    assert m.solve(nums) == expected
    assert m.minimal(nums) == expected
    assert m.split_and_merge(nums) == expected


def test_does_not_mutate_input(load):
    m = load(NAME)
    nums = [-2, 1, 3]
    m.solve(nums)
    assert nums == [-2, 1, 3]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(25)
    for _ in range(300):
        nums = sorted(rng.randint(-20, 20) for _ in range(rng.randint(0, 15)))
        expected = m.brute_force(nums)
        assert m.solve(nums) == expected
        assert m.minimal(nums) == expected
        assert m.split_and_merge(nums) == expected
