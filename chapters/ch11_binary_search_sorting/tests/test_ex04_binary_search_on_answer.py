import random

import pytest

NAME = "ex04_binary_search_on_answer"


def test_examples(load):
    m = load(NAME)
    assert m.solve([3, 6, 7, 11], 8) == 4
    assert m.min_capacity([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5) == 15


@pytest.mark.parametrize("piles, h, expected", [
    ([30, 11, 23, 4, 20], 5, 30), ([30, 11, 23, 4, 20], 6, 23), ([1], 1, 1), ([5], 10, 1),
    ([10**9], 2, 500_000_000), ([1, 1, 1], 3, 1),
])
def test_rate_edge_cases(load, piles, h, expected):
    assert load(NAME).solve(piles, h) == expected


def test_random_rungs_agree(load):
    m = load(NAME)
    rng = random.Random(1104)
    for _ in range(300):
        piles = [rng.randint(1, 40) for _ in range(rng.randint(1, 6))]
        h = rng.randint(len(piles), 50)
        k = m.solve(piles, h)
        assert k == m.brute_force(piles, h) == m.scan_from_lower_bound(piles, h)
        assert m.hours_needed(piles, k) <= h
        assert k == 1 or m.hours_needed(piles, k - 1) > h


@pytest.mark.parametrize("weights, days, expected", [
    ([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 1, 55), ([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 10, 10),
    ([3, 2, 2, 4, 1, 4], 3, 6), ([7], 1, 7),
])
def test_capacity(load, weights, days, expected):
    assert load(NAME).min_capacity(weights, days) == expected


def test_first_true(load):
    m = load(NAME)
    assert m.first_true(0, 50, lambda x: x * x >= 50) == 8
    assert m.first_true(0, 10, lambda x: True) == 0
    assert m.first_true(0, 10, lambda x: False) == 11      # sentinel: never True


@pytest.mark.parametrize("positions, m_items, expected", [
    ([1, 2, 3, 4, 7], 3, 3), ([5, 5, 5], 2, 0), ([0, 10], 2, 10), ([1, 2, 8, 4, 9], 3, 3),
])
def test_max_min_distance(load, positions, m_items, expected):
    assert load(NAME).max_min_distance(positions, m_items) == expected


def test_wrong_floor_hours_is_too_small(load):
    m = load(NAME)
    assert m.wrong_floor_hours([3, 6, 7, 11], 8) < m.solve([3, 6, 7, 11], 8)
