import random

import pytest

NAME = "ex009_majority_element_ii"


def test_examples(load):
    m = load(NAME)
    assert m.solve([3, 2, 3]) == [3]
    assert m.solve([1, 2]) == [1, 2]
    assert m.solve([1, 1, 1, 3, 3, 2, 2, 2]) == [1, 2]


@pytest.mark.parametrize("nums, expected", [
    ([], []), ([1, 2, 3], []), ([0, 0, 0], [0]), ([5], [5]), ([-1, -1, 5, 6, 7], [-1]),
    ([2, 2, 1, 1, 1, 2, 2], [1, 2]), ([1, 1, 2, 2, 3, 3, 4], []), ([4, 4, 5, 5, 6, 6], []),
])
def test_edge_cases(load, nums, expected):
    m = load(NAME)
    assert m.solve(nums) == expected
    assert m.minimal(nums) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(9)
    for _ in range(600):
        nums = [rng.randint(-2, 3) for _ in range(rng.randint(0, 14))]
        rng.shuffle(nums)
        expected = m.brute_force(nums)
        assert len(expected) <= 2
        assert m.with_counter(nums) == expected
        assert m.solve(nums) == expected
        assert m.minimal(nums) == expected
