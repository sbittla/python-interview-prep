import random

import pytest


def test_examples(load):
    m = load("ex01_representations")
    assert m.to_adj_list(4, [(0, 1), (1, 2)]) == {0: [1], 1: [0, 2], 2: [1], 3: []}
    assert m.solve(4, [(0, 1), (1, 2)]) == m.to_adj_list(4, [(0, 1), (1, 2)])
    assert m.grid_neighbors(["ab", "cd"], 0, 0) == [(1, 0), (0, 1)]


def test_directed_and_isolated(load):
    m = load("ex01_representations")
    assert m.to_adj_list(3, [(0, 1), (2, 1)], directed=True) == {0: [1], 1: [], 2: [1]}
    assert m.to_adj_list(0, []) == {}
    assert m.to_matrix(2, [(0, 1)], directed=True) == [[0, 1], [0, 0]]
    assert m.to_matrix(2, [(1, 1)]) == [[0, 0], [0, 1]]           # self-loop on the diagonal


@pytest.mark.parametrize("cell, expected", [
    ((0, 0), [(1, 0), (0, 1)]),
    ((1, 1), [(0, 1), (2, 1), (1, 0), (1, 2)]),
    ((2, 2), [(1, 2), (2, 1)]),
])
def test_grid_neighbors_order_and_bounds(load, cell, expected):
    m = load("ex01_representations")
    assert m.grid_neighbors(["...", "...", "..."], *cell) == expected


def test_single_cell_grid(load):
    m = load("ex01_representations")
    assert m.grid_neighbors(["x"], 0, 0) == []


def test_round_trips_agree(load):
    m = load("ex01_representations")
    rng = random.Random(1601)
    for _ in range(200):
        n = rng.randint(1, 8)
        edges = sorted({tuple(sorted(rng.sample(range(n), 2))) for _ in range(rng.randint(0, 10))} if n > 1 else set())
        mat = m.to_matrix(n, edges)
        assert m.matrix_to_edges(mat) == edges
        adj = m.to_adj_list(n, edges)
        for u in range(n):
            for v in range(n):
                assert (v in adj[u]) == bool(mat[u][v]) == m.has_edge_scan(edges, u, v)
