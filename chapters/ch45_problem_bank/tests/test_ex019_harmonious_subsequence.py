import random

import pytest

NAME = "ex019_harmonious_subsequence"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 3, 2, 2, 5, 2, 3, 7]) == 5
    assert m.solve([1, 2, 3, 4]) == 2
    assert m.solve([1, 1, 1, 1]) == 0


@pytest.mark.parametrize("nums, expected", [
    ([], 0), ([5], 0), ([-1, 0, -1, 5], 3), ([10**9, 10**9 - 1, 10**9], 3), ([1, 3, 5], 0),
    ([2, 2, 2, 3, 1], 4),
])
def test_edge_cases(load, nums, expected):
    m = load(NAME)
    assert m.solve(nums) == expected
    assert m.minimal(nums) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(19)
    for _ in range(600):
        nums = [rng.randint(-3, 3) for _ in range(rng.randint(0, 12))]
        expected = m.brute_force(nums)
        assert m.solve(nums) == expected
        assert m.minimal(nums) == expected
