import random

import pytest

NAME = "ex13_quickselect"


def test_examples(load):
    m = load(NAME)
    assert m.solve([3, 2, 1, 5, 6, 4], 2) == 5
    assert m.solve([3, 2, 3, 1, 2, 4, 5, 5, 6], 4) == 4


@pytest.mark.parametrize("nums, k, expected", [
    ([42], 1, 42), ([7] * 10, 3, 7), ([3, 3, 2], 2, 3), ([1, 2], 2, 1), ([-1, -5, -3], 1, -1),
])
def test_edge_cases(load, nums, k, expected):
    m = load(NAME)
    assert m.solve(nums, k) == expected == m.heap_select(nums, k)


def test_random_every_k(load):
    m = load(NAME)
    rng = random.Random(1118)
    for _ in range(100):
        nums = [rng.randint(-10, 10) for _ in range(rng.randint(1, 25))]
        for k in range(1, len(nums) + 1):
            assert m.solve(nums, k, seed=k) == m.brute_force(nums, k) == m.heap_select(nums, k)


def test_does_not_mutate(load):
    nums = [5, 1, 4]
    load(NAME).solve(nums, 1)
    assert nums == [5, 1, 4]


def test_kth_smallest_and_median(load):
    m = load(NAME)
    assert m.kth_smallest([9, 1, 8, 2, 7, 3, 6], 4) == 6
    assert m.kth_smallest([9, 1, 8], 1) == 1


def test_k_closest(load):
    m = load(NAME)
    assert m.k_closest([(1, 3), (-2, 2), (5, 8), (0, 1)], 2) == [(-2, 2), (0, 1)]
    assert m.k_closest([(1, 0), (0, 1), (2, 2)], 1) in ([(0, 1)], [(1, 0)])
    assert m.k_closest([(3, 3)], 5) == [(3, 3)]
