import itertools
import math
import random

import pytest


def _random_graph(rng, n, m, lo=0, hi=9):
    return [(rng.randrange(n), rng.randrange(n), rng.randint(lo, hi)) for _ in range(m)]


def test_examples(load):
    m = load("ex10_dijkstra")
    edges = [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1)]
    assert m.solve(4, edges, 0) == [0, 3, 1, 4]
    assert m.shortest_path(4, edges, 0, 3) == (4, [0, 2, 1, 3])
    assert m.network_delay([(2, 1, 1), (2, 3, 1), (3, 4, 1)], 4, 2) == 2
    assert m.cheapest_within_k(3, [(0, 1, 100), (1, 2, 100), (0, 2, 500)], 0, 2, 0) == 500
    assert m.cheapest_within_k(3, [(0, 1, 100), (1, 2, 100), (0, 2, 500)], 0, 2, 1) == 200


def test_edge_cases(load):
    m = load("ex10_dijkstra")
    assert m.solve(1, [], 0) == [0]
    assert m.solve(3, [(0, 1, 5)], 0) == [0, 5, math.inf]
    assert m.solve(2, [(0, 1, 9), (0, 1, 2), (0, 1, 7)], 0) == [0, 2]   # parallel edges
    assert m.solve(3, [(0, 1, 0), (1, 2, 0)], 0) == [0, 0, 0]           # zero weights
    assert m.shortest_path(3, [(0, 1, 1)], 0, 0) == (0, [0])
    assert m.shortest_path(3, [(0, 1, 1)], 0, 2) == (math.inf, [])
    assert m.network_delay([(1, 2, 1)], 2, 2) == -1
    assert m.network_delay([], 1, 1) == 0


def test_negative_edges(load):
    m = load("ex10_dijkstra")
    neg = [(0, 1, 2), (0, 2, 5), (2, 1, -4), (1, 3, 1)]
    assert m.bellman_ford(4, neg, 0) == [0, 1, 5, 2]
    assert m.dijkstra_dense(4, neg, 0) != m.bellman_ford(4, neg, 0)   # Dijkstra's assumption broken
    assert m.bellman_ford(3, [(0, 1, 1), (1, 2, -2), (2, 1, 1)], 0) is None
    # a negative cycle that src cannot reach is not reported
    assert m.bellman_ford(3, [(1, 2, -2), (2, 1, 1)], 0) == [0, math.inf, math.inf]


def test_random_all_algorithms_agree(load):
    m = load("ex10_dijkstra")
    rng = random.Random(1610)
    for _ in range(300):
        n = rng.randint(1, 9)
        edges = _random_graph(rng, n, rng.randint(0, 20))
        src = rng.randrange(n)
        d = m.solve(n, edges, src)
        assert d == m.dijkstra_dense(n, edges, src) == m.bellman_ford(n, edges, src)
        assert m.floyd_warshall(n, edges)[src] == d
        dst = rng.randrange(n)
        cost, path = m.shortest_path(n, edges, src, dst)
        assert cost == d[dst]
        if path:
            best = {}
            for u, v, w in edges:
                best[(u, v)] = min(best.get((u, v), math.inf), w)
            assert path[0] == src and path[-1] == dst
            assert sum(best[(a, b)] for a, b in zip(path, path[1:])) == cost


def test_floyd_with_negative_edges_matches_bellman_ford(load):
    m = load("ex10_dijkstra")
    rng = random.Random(1611)
    checked = 0
    for _ in range(300):
        n = rng.randint(1, 7)
        edges = _random_graph(rng, n, rng.randint(0, 10), lo=-3, hi=9)
        rows = [m.bellman_ford(n, edges, s) for s in range(n)]
        if any(r is None for r in rows):
            continue                                 # negative cycle: skip
        assert m.floyd_warshall(n, edges) == rows
        checked += 1
    assert checked > 100


def _cheapest_brute(n, flights, src, dst, k):
    best = math.inf
    adj = [[] for _ in range(n)]
    for u, v, w in flights:
        adj[u].append((v, w))

    def dfs(u, cost, edges_used):
        nonlocal best
        if u == dst:
            best = min(best, cost)
        if edges_used == k + 1:
            return
        for v, w in adj[u]:
            dfs(v, cost + w, edges_used + 1)

    dfs(src, 0, 0)
    return -1 if best == math.inf else best


def test_cheapest_within_k_random(load):
    m = load("ex10_dijkstra")
    rng = random.Random(1612)
    for _ in range(300):
        n = rng.randint(2, 6)
        flights = [(u, v, rng.randint(1, 20)) for u, v in itertools.permutations(range(n), 2)
                   if rng.random() < 0.4]
        src, dst = rng.sample(range(n), 2)
        k = rng.randint(0, 3)
        assert m.cheapest_within_k(n, flights, src, dst, k) == _cheapest_brute(n, flights, src, dst, k)
