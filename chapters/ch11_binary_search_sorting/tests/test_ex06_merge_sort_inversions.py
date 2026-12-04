import random

import pytest

NAME = "ex06_merge_sort_inversions"


def test_examples(load):
    m = load(NAME)
    assert m.solve([5, 2, 4, 6, 1, 3]) == [1, 2, 3, 4, 5, 6]
    assert m.count_inversions([2, 4, 1, 3, 5]) == 3


@pytest.mark.parametrize("nums, inversions", [
    ([], 0), ([1], 0), ([1, 2, 3], 0), ([3, 2, 1], 3), ([1, 1, 1], 0), ([3, 1, 3, 1], 3),
    ([5, 4, 3, 2, 1], 10),
])
def test_inversion_edge_cases(load, nums, inversions):
    m = load(NAME)
    assert m.count_inversions(nums) == inversions
    assert m.insertion_inversions(nums) == inversions


def test_random_sorts_and_counts(load):
    m = load(NAME)
    rng = random.Random(1106)
    for _ in range(300):
        nums = [rng.randint(-5, 5) for _ in range(rng.randint(0, 20))]
        assert m.solve(nums) == sorted(nums) == m.merge_sort_bottom_up(nums)
        expected = m.brute_force_inversions(nums)
        assert m.count_inversions(nums) == expected == m.insertion_inversions(nums)


def test_stable_and_non_mutating(load):
    m = load(NAME)
    records = [("dee", 2), ("ann", 1), ("bob", 2), ("cat", 1)]
    copy = list(records)
    assert [n for n, _ in m.solve(records, key=lambda r: r[1])] == ["ann", "cat", "dee", "bob"]
    assert records == copy


def test_merge_keeps_left_on_ties(load):
    m = load(NAME)
    left, right = [(1, "L")], [(1, "R")]
    assert m.merge(left, right, key=lambda p: p[0]) == [(1, "L"), (1, "R")]


def test_wrong_strict_less_counts_equal_pairs(load):
    m = load(NAME)
    assert m.wrong_strict_less([1, 1]) == 1
    assert m.count_inversions([1, 1]) == 0
