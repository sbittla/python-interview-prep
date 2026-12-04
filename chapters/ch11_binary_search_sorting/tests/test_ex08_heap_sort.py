import random

import pytest

NAME = "ex08_heap_sort"


def test_examples(load):
    assert load(NAME).solve([4, 10, 3, 5, 1]) == [1, 3, 4, 5, 10]


@pytest.mark.parametrize("nums", [[], [1], [2, 1], [5, 5, 5], [1, 2, 3], [-1, -5, 0]])
def test_edge_cases(load, nums):
    m = load(NAME)
    assert m.solve(nums) == sorted(nums) == m.heap_sort_heapq(nums) == m.selection_sort_max(nums)


def test_build_max_heap_is_valid(load):
    m = load(NAME)
    rng = random.Random(1109)
    for _ in range(200):
        a = [rng.randint(-20, 20) for _ in range(rng.randint(0, 25))]
        b = list(a)
        m.build_max_heap(b)
        assert m.is_max_heap(b) and sorted(b) == sorted(a)


def test_sift_down_respects_size(load):
    m = load(NAME)
    a = [1, 9, 8, 100]
    m.sift_down(a, 0, 3)            # index 3 is outside the heap: must not move
    assert a[3] == 100 and a[0] == 9


def test_in_place_random(load):
    m = load(NAME)
    rng = random.Random(1110)
    for _ in range(200):
        a = [rng.randint(-9, 9) for _ in range(rng.randint(0, 30))]
        expected = sorted(a)
        m.heap_sort_in_place(a)
        assert a == expected


def test_wrong_build_forward_not_a_heap(load):
    m = load(NAME)
    a = [1, 2, 3, 4, 5, 6, 7]
    m.wrong_build_forward(a)
    assert not m.is_max_heap(a)
