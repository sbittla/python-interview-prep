import random

import pytest

NAME = "ex015_nearby_duplicate"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 2, 3, 1], 3) is True
    assert m.solve([1, 2, 3, 1, 2, 3], 2) is False
    assert m.solve([1, 0, 1, 1], 1) is True


@pytest.mark.parametrize("nums, k, expected", [
    ([], 3, False), ([1], 0, False), ([1, 1], 0, False), ([1, 1], 1, True), ([4, 5, 6, 4], 100, True),
    ([7, 1, 2, 7, 7], 1, True), ([7, 1, 2, 7], 2, False), ([1, 2, 3], 10, False),
])
def test_edge_cases(load, nums, k, expected):
    m = load(NAME)
    assert m.solve(nums, k) is expected
    assert m.minimal(nums, k) is expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(15)
    for _ in range(800):
        nums = [rng.randint(0, 6) for _ in range(rng.randint(0, 12))]
        k = rng.randint(0, 8)
        expected = m.brute_force(nums, k)
        assert m.last_seen(nums, k) == expected
        assert m.solve(nums, k) == expected
        assert m.minimal(nums, k) == expected
