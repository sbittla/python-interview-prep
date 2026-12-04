import random

import pytest

NAME = "ex11_simple_sorts"


def test_examples(load):
    assert load(NAME).solve([5, 2, 4, 6, 1, 3]) == [1, 2, 3, 4, 5, 6]


@pytest.mark.parametrize("nums", [[], [1], [2, 2, 1], [3, 2, 1], [1, 2, 3]])
def test_edge_cases(load, nums):
    m = load(NAME)
    for f in (m.bubble_sort, m.selection_sort, m.insertion_sort):
        assert f(nums)[0] == sorted(nums), f.__name__


def test_work_counts(load):
    m = load(NAME)
    assert m.bubble_sort([1, 2, 3, 4])[1] == 0
    assert m.insertion_sort([1, 2, 3, 4])[1] == 0
    assert m.bubble_sort([4, 3, 2, 1])[1] == 6 == m.insertion_sort([4, 3, 2, 1])[1]
    assert m.selection_sort([4, 3, 2, 1])[1] == 2       # at most n - 1 swaps


def test_random_agree(load):
    m = load(NAME)
    rng = random.Random(1115)
    for _ in range(200):
        nums = [rng.randint(-5, 5) for _ in range(rng.randint(0, 15))]
        assert m.bubble_sort(nums)[0] == m.selection_sort(nums)[0] == m.solve(nums) == sorted(nums)
        assert m.bubble_sort(nums)[1] == m.insertion_sort(nums)[1]   # both = #inversions


def test_stability(load):
    m = load(NAME)
    cards = [m.Card(2, "a"), m.Card(2, "b"), m.Card(1, "c")]
    suits = lambda cs: [c.suit for c in cs]
    assert suits(m.bubble_sort(cards)[0]) == ["c", "a", "b"]
    assert suits(m.insertion_sort(cards)[0]) == ["c", "a", "b"]
    assert suits(m.selection_sort(cards)[0]) == ["c", "b", "a"]      # not stable
