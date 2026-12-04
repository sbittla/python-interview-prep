import random

import pytest

NAME = "ex082_tree_centers"


def test_examples(load):
    m = load(NAME)
    assert m.solve(4, [(1, 0), (1, 2), (1, 3)]) == [1]
    assert m.solve(6, [(3, 0), (3, 1), (3, 2), (3, 4), (5, 4)]) == [3, 4]
    assert m.solve(1, []) == [0]


@pytest.mark.parametrize(
    "n, edges, expected",
    [
        (2, [(0, 1)], [0, 1]),
        (5, [(0, 1), (1, 2), (2, 3), (3, 4)], [2]),
        (4, [(0, 1), (1, 2), (2, 3)], [1, 2]),
        (7, [(0, i) for i in range(1, 7)], [0]),
    ],
)
def test_edge_cases(load, n, edges, expected):
    m = load(NAME)
    assert m.solve(n, edges) == expected
    assert m.minimal(n, edges) == expected


def test_long_path(load):
    m = load(NAME)
    assert m.solve(20_000, [(i, i + 1) for i in range(19_999)]) == [9_999, 10_000]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(82)
    for _ in range(300):
        n = rng.randint(1, 12)
        labels = list(range(n))
        rng.shuffle(labels)
        edges = [(labels[i], labels[rng.randrange(i)]) for i in range(1, n)]
        expected = m.brute_force(n, edges)
        assert m.solve(n, edges) == expected
        assert m.minimal(n, edges) == expected
        assert m.diameter_middle(n, edges) == expected
