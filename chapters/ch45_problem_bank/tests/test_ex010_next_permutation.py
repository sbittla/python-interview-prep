import random

import pytest

NAME = "ex010_next_permutation"


def nxt(fn, nums):
    a = list(nums)
    assert fn(a) is None
    return a


def test_examples(load):
    m = load(NAME)
    assert nxt(m.solve, [1, 2, 3]) == [1, 3, 2]
    assert nxt(m.solve, [3, 2, 1]) == [1, 2, 3]
    assert nxt(m.solve, [1, 1, 5]) == [1, 5, 1]


@pytest.mark.parametrize("nums, expected", [
    ([], []), ([7], [7]), ([1, 5, 1], [5, 1, 1]), ([2, 2], [2, 2]), ([1, 3, 2], [2, 1, 3]),
    ([2, 3, 1, 3, 3], [2, 3, 3, 1, 3]),
])
def test_edge_cases(load, nums, expected):
    m = load(NAME)
    assert nxt(m.solve, nums) == expected
    assert nxt(m.minimal, nums) == expected


def test_full_cycle_visits_each_permutation_once(load):
    m = load(NAME)
    a = [1, 1, 2, 3]
    seen = []
    for _ in range(12):
        seen.append(tuple(a))
        m.solve(a)
    assert len(set(seen)) == 12 and a == [1, 1, 2, 3]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(10)
    for _ in range(300):
        nums = [rng.randint(0, 3) for _ in range(rng.randint(0, 6))]
        expected = nxt(m.brute_force, nums)
        assert nxt(m.solve, nums) == expected
        assert nxt(m.minimal, nums) == expected
