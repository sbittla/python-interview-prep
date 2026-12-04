import random

import pytest

NAME = "ex087_critical_links"


def test_examples(load):
    m = load(NAME)
    assert m.solve(4, [(0, 1), (1, 2), (2, 0), (1, 3)]) == [(1, 3)]
    assert m.solve(2, [(0, 1)]) == [(0, 1)]
    assert m.solve(2, [(0, 1), (1, 0)]) == []


@pytest.mark.parametrize(
    "n, links, expected",
    [
        (1, [], []),
        (5, [(0, 1), (2, 3)], [(0, 1), (2, 3)]),
        (6, [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 5), (5, 3)], [(2, 3)]),
        (3, [(0, 1), (1, 2), (1, 2)], [(0, 1)]),
        (4, [(3, 2), (2, 1), (1, 0)], [(0, 1), (1, 2), (2, 3)]),
    ],
)
def test_edge_cases(load, n, links, expected):
    m = load(NAME)
    assert m.solve(n, links) == expected
    assert m.minimal(n, links) == expected


def test_deep_path_and_ring(load):
    m = load(NAME)
    n = 100_000
    path = [(i, i + 1) for i in range(n - 1)]
    assert len(m.solve(n, path)) == n - 1
    assert m.solve(n, path + [(n - 1, 0)]) == []
    assert len(m.minimal(n, path)) == n - 1


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(87)
    for _ in range(400):
        n = rng.randint(1, 8)
        links = []
        for _ in range(rng.randint(0, 10)):
            a, b = rng.randrange(n), rng.randrange(n)
            if a != b:
                links.append((a, b))
        expected = m.brute_force(n, links)
        assert m.solve(n, links) == expected
        assert m.minimal(n, links) == expected
