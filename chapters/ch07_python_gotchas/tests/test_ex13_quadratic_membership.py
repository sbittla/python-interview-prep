import random

import pytest


@pytest.mark.parametrize("items, expected", [
    ([3, 1, 3, 2, 1], [3, 1, 2]),
    ([], []),
    ([7], [7]),
    (["a", "a", "a"], ["a"]),
    ([1, True, 1.0, 2], [1, 2]),          # equal values with equal hashes collapse
])
def test_dedupe(load, items, expected):
    assert load("ex13_quadratic_membership").dedupe(items) == expected


def test_matches_buggy_on_random_input(load):
    m = load("ex13_quadratic_membership")
    rng = random.Random(13)
    for _ in range(100):
        xs = [rng.randint(0, 20) for _ in range(rng.randint(0, 40))]
        assert m.dedupe(xs) == m.buggy_dedupe(xs) == list(dict.fromkeys(xs))


def test_comparison_counts(load):
    m = load("ex13_quadratic_membership")
    assert m.comparisons_used(m.buggy_dedupe, 200) == 200 * 199 // 2
    assert m.comparisons_used(m.dedupe, 200) < 200          # O(1) average per lookup
