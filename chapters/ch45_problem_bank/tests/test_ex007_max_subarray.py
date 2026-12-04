import random

import pytest

NAME = "ex007_max_subarray"


def test_examples(load):
    m = load(NAME)
    nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
    assert m.solve(nums) == 6
    assert m.best_range(nums) == (3, 6)
    assert m.solve([-3, -1, -2]) == -1


@pytest.mark.parametrize("nums, total, rng", [
    ([5], 5, (0, 0)), ([-3, -1, -2], -1, (1, 1)), ([0, 0, 1], 1, (0, 2)),
    ([5, -9, 5], 5, (0, 0)), ([1, 2, -1, 3], 5, (0, 3)), ([-1, 0, -2], 0, (1, 1)),
])
def test_edge_cases(load, nums, total, rng):
    m = load(NAME)
    assert m.solve(nums) == total
    assert m.minimal(nums) == total
    assert m.best_range(nums) == rng


def test_random_matches_brute_force(load):
    m = load(NAME)
    r = random.Random(7)
    for _ in range(500):
        nums = [r.randint(-5, 5) for _ in range(r.randint(1, 12))]
        best, i, j = m.brute_force_range(nums)
        assert m.solve(nums) == best
        assert m.minimal(nums) == best
        assert m.best_range(nums) == (i, j)
