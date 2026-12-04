import random

import pytest


@pytest.mark.parametrize("grid, expected", [
    ([".##", "#.#", "##."], 2),
    (["..#", "#..", "##."], 0),
    (["."], 0),
    ([".####."], 4),
    ([".", "#", "#", "."], 2),
    ([".#...", "##.#.", "..##.", "#.###", "###.."], 2),
])
def test_cases(load, grid, expected):
    m = load("ex11_zero_one_bfs")
    assert m.solve(grid) == expected


def test_plain_bfs_is_wrong(load):
    m = load("ex11_zero_one_bfs")
    snake = ["...", "##.", "#..", "#.#", "..."]
    assert m.solve(snake) == 0
    assert m.plain_bfs_wrong(snake) > 0


def test_random_against_dijkstra(load):
    m = load("ex11_zero_one_bfs")
    rng = random.Random(1611)
    for _ in range(400):
        r, c = rng.randint(1, 7), rng.randint(1, 7)
        g = [list("".join(rng.choice(".#") for _ in range(c))) for _ in range(r)]
        g[0][0] = g[-1][-1] = "."
        g = ["".join(row) for row in g]
        assert m.solve(g) == m.dijkstra_grid(g)


@pytest.mark.parametrize("arrows, expected", [
    (["RRR", "LLD", "RRD"], 1),
    (["RRRR", "LLLL", "RRRR", "LLLL"], 3),
    (["R"], 0),
    (["DL", "RU"], 0),          # (0,0) points down, (1,0) points right: free path
    (["LL", "LL"], 2),
])
def test_arrows(load, arrows, expected):
    m = load("ex11_zero_one_bfs")
    assert m.min_arrow_changes(arrows) == expected


def test_arrows_random_against_dijkstra(load):
    m = load("ex11_zero_one_bfs")
    import heapq
    rng = random.Random(1621)
    for _ in range(200):
        r, c = rng.randint(1, 5), rng.randint(1, 5)
        g = ["".join(rng.choice("RLDU") for _ in range(c)) for _ in range(r)]
        dist = {(0, 0): 0}
        heap = [(0, 0, 0)]
        while heap:
            d, i, j = heapq.heappop(heap)
            if d > dist[(i, j)]:
                continue
            for di, dj in m.DIRS:
                ni, nj = i + di, j + dj
                if 0 <= ni < r and 0 <= nj < c:
                    nd = d + (m.ARROW[g[i][j]] != (di, dj))
                    if nd < dist.get((ni, nj), 10**9):
                        dist[(ni, nj)] = nd
                        heapq.heappush(heap, (nd, ni, nj))
        assert m.min_arrow_changes(g) == dist[(r - 1, c - 1)]
