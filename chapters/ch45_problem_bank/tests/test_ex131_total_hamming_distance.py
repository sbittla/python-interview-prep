import random

import pytest

NAME = "ex131_total_hamming_distance"


def test_examples(load):
    m = load(NAME)
    assert m.solve([4, 14, 2]) == 6
    assert m.solve([4, 14, 4]) == 4
    assert m.solve([7]) == 0


@pytest.mark.parametrize("nums, expected", [
    ([], 0),
    ([5, 5, 5], 0),
    ([0, 2**31 - 1], 31),
    ([0, 1, 0, 1], 4),
])
def test_edge_cases(load, nums, expected):
    m = load(NAME)
    assert m.solve(nums) == expected
    assert m.minimal(nums) == expected
    assert m.brute_force(nums) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(131)
    for _ in range(300):
        nums = [rng.randint(0, rng.choice([7, 1000, 2**31 - 1])) for _ in range(rng.randint(0, 25))]
        expected = m.brute_force(nums)
        assert m.solve(nums) == expected
        assert m.minimal(nums) == expected
