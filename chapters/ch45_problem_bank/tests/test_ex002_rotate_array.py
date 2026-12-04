import random

import pytest

NAME = "ex002_rotate_array"


def rotated(fn, nums, k):
    a = list(nums)
    assert fn(a, k) is None
    return a


def test_examples(load):
    m = load(NAME)
    assert rotated(m.solve, [1, 2, 3, 4, 5, 6, 7], 3) == [5, 6, 7, 1, 2, 3, 4]
    assert rotated(m.solve, [-1, -100, 3, 99], 2) == [3, 99, -1, -100]


@pytest.mark.parametrize("nums, k, expected", [
    ([], 3, []), ([1], 7, [1]), ([1, 2, 3], 3, [1, 2, 3]), ([1, 2, 3], 0, [1, 2, 3]),
    ([1, 2, 3, 4], 10**9 + 1, [4, 1, 2, 3]),
])
def test_edge_cases(load, nums, k, expected):
    m = load(NAME)
    assert rotated(m.solve, nums, k) == expected
    assert rotated(m.minimal, nums, k) == expected


def test_in_place_same_object(load):
    m = load(NAME)
    a = [1, 2, 3, 4]
    alias = a
    m.solve(a, 1)
    assert alias == [4, 1, 2, 3]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(2)
    for _ in range(300):
        nums = [rng.randint(-9, 9) for _ in range(rng.randint(0, 12))]
        k = rng.randint(0, 40)
        expected = rotated(m.brute_force, nums, k)
        assert rotated(m.solve, nums, k) == expected
        assert rotated(m.extra_array, nums, k) == expected
        assert rotated(m.minimal, nums, k) == expected
