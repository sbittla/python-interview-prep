import random

import pytest

NAME = "ex043_single_in_sorted_pairs"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 1, 2, 3, 3, 4, 4, 8, 8]) == 2
    assert m.solve([3, 3, 7, 7, 10, 11, 11]) == 10
    assert m.solve([5]) == 5


@pytest.mark.parametrize("nums, expected", [
    ([0, 1, 1], 0),
    ([2, 2, 9], 9),
    ([-4, -4, -1, -1, 6], 6),
    ([-7, 0, 0], -7),
])
def test_edge_cases(load, nums, expected):
    m = load(NAME)
    assert m.solve(nums) == expected
    assert m.minimal(nums) == expected
    assert m.pair_walk(nums) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(43)
    for _ in range(400):
        values = rng.sample(range(-50, 50), rng.randint(1, 12))
        single = rng.choice(values)
        nums = sorted(v for v in values for _ in range(1 if v == single else 2))
        assert m.brute_force(nums) == single
        assert m.solve(nums) == single
        assert m.minimal(nums) == single
        assert m.pair_walk(nums) == single
