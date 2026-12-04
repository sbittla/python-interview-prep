import random

import pytest

NAME = "ex07_quick_sort"


def test_examples(load):
    m = load(NAME)
    assert m.solve([3, 6, 1, 8, 2, 9, 2]) == [1, 2, 2, 3, 6, 8, 9]
    assert m.sort_colors([2, 0, 2, 1, 1, 0]) == [0, 0, 1, 1, 2, 2]


@pytest.mark.parametrize("nums", [[], [4], [2, 1], [7] * 6, [1, 2, 3, 4], [4, 3, 2, 1], [0, -1, 0, -1]])
def test_edge_cases_every_variant(load, nums):
    m = load(NAME)
    expected = sorted(nums)
    assert m.solve(nums) == expected
    assert m.naive_quick_sort(nums) == expected
    for inplace in (m.quick_sort_lomuto, m.quick_sort_hoare):
        a = list(nums)
        inplace(a)
        assert a == expected, inplace.__name__


def test_partition_postconditions(load):
    m = load(NAME)
    rng = random.Random(1107)
    for _ in range(200):
        a = [rng.randint(0, 9) for _ in range(rng.randint(1, 15))]
        b = list(a)
        p = m.partition_lomuto(b, 0, len(b) - 1)
        assert all(x < b[p] for x in b[:p]) and all(x >= b[p] for x in b[p + 1:])
        c = list(a)
        j = m.partition_hoare(c, 0, len(c) - 1)
        assert 0 <= j < len(c) - 1 or len(c) == 1
        assert max(c[:j + 1]) <= min(c[j + 1:] or [10])
        d = list(a)
        pivot = a[0]
        lt, gt = m.partition_3way(d, 0, len(d) - 1, pivot)
        assert all(x < pivot for x in d[:lt]) and all(x == pivot for x in d[lt:gt + 1])
        assert all(x > pivot for x in d[gt + 1:]) and sorted(d) == sorted(a)


def test_random_large_and_sorted_input(load):
    m = load(NAME)
    rng = random.Random(1108)
    data = [rng.randint(0, 100) for _ in range(2000)]
    assert m.solve(data) == sorted(data)
    sorted_input = list(range(3000))
    a = list(sorted_input)
    m.quick_sort_lomuto(a)          # random pivot: no deep recursion on sorted input
    assert a == sorted_input


def test_solve_does_not_mutate(load):
    nums = [3, 1, 2]
    load(NAME).solve(nums)
    assert nums == [3, 1, 2]


def test_wrong_hoare_split_fails(load):
    a = [2, 3, 1]
    load(NAME).wrong_hoare_split(a)
    assert a != [1, 2, 3]
