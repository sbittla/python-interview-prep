import random

import pytest

NAME = "ex037_min_subarray_len"


def test_examples(load):
    m = load(NAME)
    assert m.solve(7, [2, 3, 1, 2, 4, 3]) == 2
    assert m.solve(4, [1, 4, 4]) == 1
    assert m.solve(11, [1, 1, 1, 1, 1]) == 0


@pytest.mark.parametrize("target, nums, expected", [
    (15, [1, 2, 3, 4, 5], 5),
    (3, [5], 1),
    (1, [], 0),
    (6, [5], 0),
])
def test_edge_cases(load, target, nums, expected):
    m = load(NAME)
    assert m.solve(target, nums) == expected
    assert m.minimal(target, nums) == expected
    assert m.prefix_bisect(target, nums) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(37)
    for _ in range(400):
        nums = [rng.randint(1, 9) for _ in range(rng.randint(0, 12))]
        target = rng.randint(1, 60)
        expected = m.brute_force(target, nums)
        assert m.solve(target, nums) == expected
        assert m.minimal(target, nums) == expected
        assert m.prefix_bisect(target, nums) == expected
