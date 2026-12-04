import random

import pytest

NAME = "ex090_visit_every_node"


def test_examples(load):
    m = load(NAME)
    assert m.solve([[1, 2, 3], [0], [0], [0]]) == 4
    assert m.solve([[1], [0, 2, 4], [1, 3, 4], [2], [1, 2]]) == 4
    assert m.solve([[]]) == 0


@pytest.mark.parametrize(
    "graph, expected",
    [
        ([[1], [0]], 1),
        ([[1], [0, 2], [1, 3], [2]], 3),
        ([[1, 2], [0, 2], [0, 1]], 2),
        ([[1, 2, 3, 4], [0], [0], [0], [0]], 6),
    ],
)
def test_edge_cases(load, graph, expected):
    m = load(NAME)
    assert m.solve(graph) == expected
    assert m.minimal(graph) == expected
    assert m.held_karp(graph) == expected


def test_twelve_node_star_and_path(load):
    m = load(NAME)
    n = 12
    star = [list(range(1, n))] + [[0] for _ in range(n - 1)]
    assert m.solve(star) == 2 * (n - 2)
    path = [[j for j in (i - 1, i + 1) if 0 <= j < n] for i in range(n)]
    assert m.solve(path) == n - 1


def _random_connected(rng, n):
    edges = {(rng.randrange(i), i) for i in range(1, n)}
    for _ in range(rng.randint(0, n)):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            edges.add((min(a, b), max(a, b)))
    graph = [[] for _ in range(n)]
    for a, b in sorted(edges):
        graph[a].append(b)
        graph[b].append(a)
    return graph


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(90)
    for _ in range(150):
        graph = _random_connected(rng, rng.randint(1, 7))
        expected = m.brute_force(graph)
        assert m.solve(graph) == expected
        assert m.minimal(graph) == expected
        assert m.held_karp(graph) == expected
