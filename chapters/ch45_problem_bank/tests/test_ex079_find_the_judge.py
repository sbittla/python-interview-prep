import random

import pytest

NAME = "ex079_find_the_judge"


def test_examples(load):
    m = load(NAME)
    assert m.solve(2, [(1, 2)]) == 2
    assert m.solve(3, [(1, 3), (2, 3), (3, 1)]) == -1
    assert m.solve(1, []) == 1


@pytest.mark.parametrize(
    "n, trust, expected",
    [
        (2, [], -1),
        (3, [(1, 3), (2, 3)], 3),
        (3, [(1, 2), (2, 3)], -1),
        (4, [(1, 3), (1, 4), (2, 3), (2, 4), (4, 3)], 3),
        (3, [(1, 3), (2, 3), (3, 2)], -1),
    ],
)
def test_edge_cases(load, n, trust, expected):
    m = load(NAME)
    assert m.solve(n, trust) == expected
    assert m.minimal(n, trust) == expected
    assert m.two_arrays(n, trust) == expected


def test_large_star(load):
    m = load(NAME)
    n = 100_000
    assert m.solve(n, [(p, 7) for p in range(1, n + 1) if p != 7]) == 7


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(79)
    for _ in range(300):
        n = rng.randint(1, 6)
        pairs = [(a, b) for a in range(1, n + 1) for b in range(1, n + 1) if a != b]
        if rng.random() < 0.5 and n > 1:
            j = rng.randint(1, n)
            pairs = [(a, b) for a, b in pairs if a != j]
            must = [(a, j) for a in range(1, n + 1) if a != j]
            rest = [p for p in pairs if p[1] != j]
            trust = must + rng.sample(rest, rng.randint(0, len(rest)))
        else:
            trust = rng.sample(pairs, rng.randint(0, len(pairs)))
        rng.shuffle(trust)
        expected = m.brute_force(n, trust)
        assert m.solve(n, trust) == expected
        assert m.minimal(n, trust) == expected
