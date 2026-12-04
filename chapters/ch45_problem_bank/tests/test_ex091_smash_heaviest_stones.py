import random

import pytest

NAME = "ex091_smash_heaviest_stones"


def test_examples(load):
    m = load(NAME)
    assert m.solve([2, 7, 4, 1, 8, 1]) == 1
    assert m.solve([3, 3]) == 0
    assert m.solve([5]) == 5


@pytest.mark.parametrize(
    "stones, expected",
    [([], 0), ([1] * 7, 1), ([1] * 8, 0), ([10, 4, 2, 10], 2), ([10**9, 1], 10**9 - 1)],
)
def test_edge_cases(load, stones, expected):
    m = load(NAME)
    assert m.solve(stones) == expected
    assert m.minimal(stones) == expected


def test_input_not_mutated(load):
    m = load(NAME)
    stones = [2, 7, 4, 1, 8, 1]
    m.solve(stones)
    m.minimal(stones)
    assert stones == [2, 7, 4, 1, 8, 1]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(91)
    for _ in range(300):
        stones = [rng.randint(1, 20) for _ in range(rng.randint(0, 15))]
        expected = m.brute_force(stones)
        assert m.solve(stones) == expected
        assert m.minimal(stones) == expected
