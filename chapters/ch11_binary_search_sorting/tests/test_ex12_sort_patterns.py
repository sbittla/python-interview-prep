import random

import pytest

NAME = "ex12_sort_patterns"


def test_examples(load):
    m = load(NAME)
    assert m.solve([3, 30, 34, 5, 9]) == "9534330"
    assert m.merge_intervals([[1, 3], [8, 10], [2, 6], [15, 18]]) == [[1, 6], [8, 10], [15, 18]]
    assert m.h_index([3, 0, 6, 1, 5]) == 3


@pytest.mark.parametrize("nums, expected", [
    ([0, 0], "0"), ([1], "1"), ([10, 2], "210"), ([121, 12], "12121"), ([], ""), ([0, 1], "10"),
])
def test_largest_number_edges(load, nums, expected):
    assert load(NAME).solve(nums) == expected


def test_largest_number_matches_brute(load):
    m = load(NAME)
    rng = random.Random(1116)
    for _ in range(150):
        nums = [rng.choice([0, 1, 3, 9, 10, 30, 34, 5, 121, 12, 99, 989]) for _ in range(rng.randint(1, 5))]
        assert m.solve(nums) == m.brute_force(nums)


@pytest.mark.parametrize("intervals, expected", [
    ([], []), ([[1, 4], [4, 5]], [[1, 5]]), ([[1, 10], [2, 3], [4, 5]], [[1, 10]]),
    ([[5, 6], [1, 2]], [[1, 2], [5, 6]]), ([[1, 1]], [[1, 1]]),
])
def test_merge_intervals_edges(load, intervals, expected):
    assert load(NAME).merge_intervals(intervals) == expected


def test_multi_key_sorts_agree(load):
    m = load(NAME)
    rows = [("eve", "ops", 90), ("bob", "eng", 120), ("amy", "eng", 120),
            ("dan", "ops", 95), ("cal", "eng", 100)]
    expected = [("amy", "eng", 120), ("bob", "eng", 120), ("cal", "eng", 100),
                ("dan", "ops", 95), ("eve", "ops", 90)]
    assert m.sort_employees(rows) == expected == m.sort_employees_multipass(rows)


def test_h_index_random(load):
    m = load(NAME)
    rng = random.Random(1117)
    for _ in range(200):
        c = [rng.randint(0, 10) for _ in range(rng.randint(0, 10))]
        brute = max(h for h in range(len(c) + 1) if sum(x >= h for x in c) >= h)
        assert m.h_index(c) == brute == m.h_index_counting(c)


def test_wrong_string_sort(load):
    assert load(NAME).wrong_string_sort([3, 30, 34, 5, 9]) == "9534303"
