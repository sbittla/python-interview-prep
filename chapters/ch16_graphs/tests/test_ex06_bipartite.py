import random

import pytest


def test_examples(load):
    m = load("ex06_bipartite")
    assert m.solve([[1, 3], [0, 2], [1, 3], [0, 2]]) == [0, 1, 0, 1]
    assert m.solve([[1, 2], [0, 2], [0, 1]]) is None


@pytest.mark.parametrize("adj, ok", [
    ([[], [], []], True),                         # no edges
    ([[1], [0], [3, 4], [2, 4], [2, 3]], False),  # second component has the odd cycle
    ([[0]], False),                               # self-loop
    ([[1], [0, 2], [1, 3], [2, 4], [3]], True),   # path
])
def test_edge_cases(load, adj, ok):
    m = load("ex06_bipartite")
    assert m.is_bipartite(adj) is ok


def test_bipartition(load):
    m = load("ex06_bipartite")
    assert m.possible_bipartition(4, [(1, 2), (1, 3), (2, 4)]) is True
    assert m.possible_bipartition(3, [(1, 2), (1, 3), (2, 3)]) is False
    assert m.possible_bipartition(1, []) is True


def test_random_against_brute(load):
    m = load("ex06_bipartite")
    rng = random.Random(1606)
    for _ in range(300):
        n = rng.randint(1, 9)
        adj = [[] for _ in range(n)]
        for _ in range(rng.randint(0, 10)):
            u, v = rng.randrange(n), rng.randrange(n)
            if u != v and v not in adj[u]:
                adj[u].append(v)
                adj[v].append(u)
        col = m.solve(adj)
        assert col == m.brute_force(adj)
        if col is not None:
            assert all(col[u] != col[v] for u in range(n) for v in adj[u])
