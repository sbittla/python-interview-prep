import random

import pytest


@pytest.mark.parametrize("n, edges, expected", [
    (3, [(0, 1), (1, 2), (2, 0)], True),
    (4, [(0, 1), (1, 2), (2, 3)], False),
    (4, [(0, 1), (2, 3)], False),
    (0, [], False),
    (5, [(0, 1), (0, 2), (3, 4), (4, 0), (3, 1)], True),
])
def test_undirected(load, n, edges, expected):
    m = load("ex07_cycle_detection")
    assert m.has_cycle_undirected(n, edges) is expected
    assert m.has_cycle_undirected_dsu(n, edges) is expected


@pytest.mark.parametrize("n, edges, expected", [
    (4, [(0, 1), (0, 2), (1, 3), (2, 3)], False),     # diamond: shared descendant, no cycle
    (4, [(0, 1), (1, 2), (2, 3), (3, 1)], True),
    (2, [(0, 1), (1, 1)], True),                      # self-loop
    (2, [(0, 1), (1, 0)], True),
    (0, [], False),
])
def test_directed(load, n, edges, expected):
    m = load("ex07_cycle_detection")
    assert m.solve(n, edges) is expected


def test_find_cycle_examples(load):
    m = load("ex07_cycle_detection")
    assert m.find_cycle(4, [(0, 1), (1, 2), (2, 3), (3, 1)]) == [1, 2, 3, 1]
    assert m.find_cycle(2, [(0, 1), (1, 1)]) == [1, 1]
    assert m.find_cycle(3, [(0, 1), (1, 2)]) == []


def test_visited_only_is_wrong_on_diamond(load):
    m = load("ex07_cycle_detection")
    assert m.wrong_visited_only(4, [(0, 1), (0, 2), (1, 3), (2, 3)]) is True


def test_random_directed_against_brute(load):
    m = load("ex07_cycle_detection")
    rng = random.Random(1607)
    for _ in range(400):
        n = rng.randint(1, 8)
        edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 10))]
        cyc = m.find_cycle(n, edges)
        assert bool(cyc) == m.brute_force(n, edges) == m.solve(n, edges)
        if cyc:
            es = set(edges)
            assert cyc[0] == cyc[-1] and all((a, b) in es for a, b in zip(cyc, cyc[1:]))


def test_random_undirected_dfs_equals_dsu(load):
    m = load("ex07_cycle_detection")
    rng = random.Random(1617)
    for _ in range(400):
        n = rng.randint(2, 9)
        edges = list({tuple(sorted(rng.sample(range(n), 2))) for _ in range(rng.randint(0, 9))})
        assert m.has_cycle_undirected(n, edges) == m.has_cycle_undirected_dsu(n, edges)


def test_long_chain_iterative(load):
    m = load("ex07_cycle_detection")
    n = 50_000
    chain = [(i, i + 1) for i in range(n - 1)]
    assert m.solve(n, chain) is False
    assert m.solve(n, chain + [(n - 1, 0)]) is True
