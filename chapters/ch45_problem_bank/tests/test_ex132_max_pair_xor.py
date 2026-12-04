import random

import pytest

NAME = "ex132_max_pair_xor"


def test_examples(load):
    m = load(NAME)
    assert m.solve([3, 10, 5, 25, 2, 8]) == 28
    assert m.solve([0]) == 0
    assert m.solve([14, 70, 53, 83, 49, 91, 36, 80, 92, 51, 66, 70]) == 127


@pytest.mark.parametrize("nums, expected", [
    ([8, 8, 8], 0),
    ([0, 2**31 - 1], 2**31 - 1),
    ([1, 2, 4, 8, 16], 24),
    ([7, 8], 15),
    ([8, 7, 15], 15),           # the best pair skips the largest number
])
def test_edge_cases(load, nums, expected):
    m = load(NAME)
    assert m.solve(nums) == expected
    assert m.minimal(nums) == expected
    assert m.trie_max_xor(nums) == expected
    assert m.brute_force(nums) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(132)
    for _ in range(500):
        hi = rng.choice([1, 15, 255, 2**31 - 1])
        nums = [rng.randint(0, hi) for _ in range(rng.randint(1, 20))]
        expected = m.brute_force(nums)
        assert m.solve(nums) == expected
        assert m.minimal(nums) == expected
        assert m.trie_max_xor(nums) == expected
