import random

import pytest

NAME = "ex09_counting_bucket_sort"


def test_examples(load):
    m = load(NAME)
    assert m.solve([4, -1, 2, 4, 0, -1]) == [-1, -1, 0, 2, 4, 4]
    assert m.top_k_frequent([1, 1, 1, 2, 2, 3], 2) == [1, 2]


@pytest.mark.parametrize("nums", [[], [3], [2, 2, 2], [-5, -9], [0, -1, 1, 0]])
def test_counting_edge_cases(load, nums):
    assert load(NAME).solve(nums) == sorted(nums)


def test_counting_random(load):
    m = load(NAME)
    rng = random.Random(1111)
    for _ in range(200):
        nums = [rng.randint(-20, 20) for _ in range(rng.randint(0, 30))]
        assert m.solve(nums) == sorted(nums)


def test_counting_sort_is_stable(load):
    m = load(NAME)
    rng = random.Random(1112)
    records = [(f"r{i}", rng.randint(0, 3)) for i in range(40)]
    out = m.counting_sort_stable(records, key=lambda r: r[1], k=4)
    assert out == sorted(records, key=lambda r: r[1])     # sorted() is stable too


def test_bucket_sort(load):
    m = load(NAME)
    rng = random.Random(1113)
    vals = [rng.random() for _ in range(100)]
    assert m.bucket_sort(vals) == sorted(vals)
    assert m.bucket_sort([]) == []
    assert m.bucket_sort([0.5, 0.5, 0.0]) == [0.0, 0.5, 0.5]
    assert m.bucket_sort([0.9, 0.1], n_buckets=1) == [0.1, 0.9]


@pytest.mark.parametrize("nums, k, expected", [
    ([5, 5, 7, 7, 9], 2, [5, 7]), ([4], 1, [4]), ([1, 2, 3], 3, [1, 2, 3]), ([3, 3, 1, 2, 2, 2], 1, [2]),
])
def test_top_k_frequent(load, nums, k, expected):
    assert load(NAME).top_k_frequent(nums, k) == expected


def test_wrong_no_offset_corrupts_negatives(load):
    m = load(NAME)
    assert m.wrong_no_offset([2, -1, 0]) == [0, 2, 2]
    assert m.wrong_no_offset([2, 0, 1]) == [0, 1, 2]       # correct without negatives
