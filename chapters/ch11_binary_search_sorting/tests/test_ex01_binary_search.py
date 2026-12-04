import random

import pytest

NAME = "ex01_binary_search"
NUMS = [-3, 0, 4, 7, 9, 12, 15, 20]


def test_examples(load):
    m = load(NAME)
    assert m.solve([-3, 0, 4, 7, 9, 12], 7) == 3
    assert m.solve([-3, 0, 4, 7, 9, 12], 5) == -1
    assert m.solve([], 1) == -1


@pytest.mark.parametrize("target, expected", [
    (-3, 0), (20, 7), (9, 4), (-10, -1), (100, -1), (5, -1),
])
def test_ends_and_misses_all_variants(load, target, expected):
    m = load(NAME)
    for f in (m.solve, m.search_half_open, m.search_recursive, m.exponential_search, m.brute_force):
        assert f(NUMS, target) == expected, f.__name__


@pytest.mark.parametrize("nums, target, expected", [
    ([], 1, -1), ([5], 5, 0), ([5], 4, -1), ([5], 6, -1), ([1, 2], 2, 1), ([1, 2], 1, 0),
])
def test_tiny_inputs(load, nums, target, expected):
    m = load(NAME)
    assert m.solve(nums, target) == expected
    assert m.search_half_open(nums, target) == expected
    assert m.exponential_search(nums, target) == expected


def test_duplicates_return_a_matching_index(load):
    m = load(NAME)
    nums = [1, 2, 2, 2, 3]
    assert nums[m.solve(nums, 2)] == 2


def test_random_all_rungs_agree(load):
    m = load(NAME)
    rng = random.Random(1101)
    for _ in range(400):
        nums = sorted(rng.sample(range(-50, 50), rng.randint(0, 20)))
        t = rng.randint(-55, 55)
        expected = m.brute_force(nums, t)
        assert m.solve(nums, t) == expected
        assert m.search_half_open(nums, t) == expected
        assert m.search_recursive(nums, t) == expected
        assert m.exponential_search(nums, t) == expected


def test_trace_shows_empty_interval_on_miss(load):
    lines = load(NAME).trace(NUMS, 5)
    assert lines[-1].endswith("return -1") and len(lines) <= 4


def test_wrong_closed_lt_misses_last_candidate(load):
    assert load(NAME).wrong_closed_lt([5], 5) == -1


def test_int32_overflow_demo(load):
    naive, safe = load(NAME).mid_int32(2_000_000_000, 2_100_000_000)
    assert naive < 0 and safe == 2_050_000_000
