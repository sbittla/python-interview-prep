import random

import pytest

NAME = "ex10_radix_sort"


def test_examples(load):
    m = load(NAME)
    assert m.solve([170, 45, 75, 90, 802, 24, 2, 66]) == [2, 24, 45, 66, 75, 90, 170, 802]
    assert m.solve([3, -10, 0, -2, 7]) == [-10, -2, 0, 3, 7]


@pytest.mark.parametrize("nums", [[], [0], [5, 5, 0], [-1], [-100, -10, -1], [10, 1, 100, 0]])
def test_edge_cases(load, nums):
    assert load(NAME).solve(nums) == sorted(nums)


def test_random_wide_range(load):
    m = load(NAME)
    rng = random.Random(1114)
    for _ in range(200):
        nums = [rng.randint(-10**6, 10**6) for _ in range(rng.randint(0, 40))]
        assert m.solve(nums) == sorted(nums)


def test_counting_pass_is_stable_by_digit(load):
    m = load(NAME)
    out = m.counting_pass([21, 11, 32, 12, 31], 1)
    assert out == [21, 11, 31, 32, 12]


def test_strings(load):
    m = load(NAME)
    words = ["dab", "cab", "fad", "bad", "dad", "ebb", "ace", "add", "fed", "bed", "fee", "bee"]
    assert m.radix_sort_strings(words) == sorted(words)
    assert m.radix_sort_strings([]) == []


def test_wrong_msd_passes(load):
    m = load(NAME)
    data = [170, 45, 75, 90, 802, 24, 2, 66]
    assert m.wrong_msd_passes(data) != sorted(data)
