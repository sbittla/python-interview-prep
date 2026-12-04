import random

import pytest

NAME = "ex093_nth_smooth_number"


def test_examples(load):
    m = load(NAME)
    assert m.solve(10, [2, 3, 5]) == 12
    assert m.solve(1, [2, 7]) == 1
    assert m.solve(12, [2, 7, 13, 19]) == 32


@pytest.mark.parametrize(
    "n, primes, expected",
    [(5, [3], 81), (2, [5], 5), (1690, [2, 3, 5], 2123366400), (7, [2, 3], 9)],
)
def test_edge_cases(load, n, primes, expected):
    m = load(NAME)
    assert m.solve(n, primes) == expected
    assert m.minimal(n, primes) == expected
    assert m.k_pointers(n, primes) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(93)
    pool = [2, 3, 5, 7, 11, 13]
    checked_by_brute = 0
    for _ in range(200):
        primes = sorted(rng.sample(pool, rng.randint(1, 4)))
        n = rng.randint(1, 40)
        got = m.solve(n, primes)
        assert m.minimal(n, primes) == got
        assert m.heap_with_seen(n, primes) == got
        assert m.k_pointers(n, primes) == got
        if got <= 20_000:  # brute force scans every integer up to the answer
            assert m.brute_force(n, primes) == got
            checked_by_brute += 1
    assert checked_by_brute >= 50
