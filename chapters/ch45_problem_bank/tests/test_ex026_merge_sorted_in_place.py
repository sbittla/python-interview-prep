import random

import pytest

NAME = "ex026_merge_sorted_in_place"


def test_examples(load):
    m = load(NAME)
    a = [1, 2, 3, 0, 0, 0]
    assert m.solve(a, 3, [2, 5, 6], 3) is None
    assert a == [1, 2, 2, 3, 5, 6]
    a = [0]
    m.solve(a, 0, [1], 1)
    assert a == [1]


@pytest.mark.parametrize("first, m_, second, expected", [
    ([1, 2], 2, [], [1, 2]),
    ([0, 0], 0, [-1, 7], [-1, 7]),
    ([4, 5, 6, 0, 0, 0], 3, [1, 2, 3], [1, 2, 3, 4, 5, 6]),
    ([2, 2, 0, 0], 2, [2, 2], [2, 2, 2, 2]),
    ([-5, 0, 9, 9], 2, [-6, 1], [-6, -5, 0, 1]),
])
def test_edge_cases(load, first, m_, second, expected):
    mod = load(NAME)
    for fn in (mod.solve, mod.minimal, mod.copy_then_merge):
        a = list(first)
        fn(a, m_, list(second), len(second))
        assert a == expected


def test_same_list_object(load):
    m = load(NAME)
    a = [1, 3, 0]
    ref = a
    m.solve(a, 2, [2], 1)
    assert ref is a and a == [1, 2, 3]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(26)
    for _ in range(300):
        x = sorted(rng.randint(-9, 9) for _ in range(rng.randint(0, 8)))
        y = sorted(rng.randint(-9, 9) for _ in range(rng.randint(0, 8)))
        results = []
        for fn in (m.brute_force, m.solve, m.minimal, m.copy_then_merge):
            a = x + [0] * len(y)
            fn(a, len(x), list(y), len(y))
            results.append(a)
        assert all(r == sorted(x + y) for r in results)
