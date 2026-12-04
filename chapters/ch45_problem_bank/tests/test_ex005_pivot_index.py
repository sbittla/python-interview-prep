import random

import pytest

NAME = "ex005_pivot_index"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 7, 3, 6, 5, 6]) == 3
    assert m.solve([1, 2, 3]) == -1
    assert m.solve([2, 1, -1]) == 0


@pytest.mark.parametrize("nums, expected", [
    ([], -1), ([5], 0), ([0, 0, 0], 0), ([1, -1, 4], 2), ([-1, -1, 0, 1, 1, 0], 5), ([1, 1], -1),
])
def test_edge_cases(load, nums, expected):
    m = load(NAME)
    assert m.solve(nums) == expected
    assert m.minimal(nums) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(5)
    for _ in range(500):
        nums = [rng.randint(-3, 3) for _ in range(rng.randint(0, 10))]
        expected = m.brute_force(nums)
        assert m.solve(nums) == expected
        assert m.minimal(nums) == expected
