import random


def test_dsu_basics(load):
    m = load("ex09_union_find")
    d = m.DSU(5)
    assert d.count == 5
    assert d.union(0, 1) and d.union(2, 3)
    assert not d.union(1, 0)                  # already joined
    assert d.connected(0, 1) and not d.connected(1, 2)
    assert d.count == 3
    d.union(1, 3)
    assert d.connected(0, 2) and d.count == 2


def test_path_compression_flattens(load):
    m = load("ex09_union_find")
    d = m.DSU(5)
    d.parent = [0, 0, 1, 2, 3]
    assert d.find(4) == 0
    assert d.parent[4] in (0, 1, 2) and d.parent[4] != 3   # 4 now skips ahead


def test_dsu_against_quick_find(load):
    m = load("ex09_union_find")
    rng = random.Random(1609)
    for _ in range(100):
        n = rng.randint(1, 30)
        d, q = m.DSU(n), m.QuickFind(n)
        for _ in range(40):
            a, b = rng.randrange(n), rng.randrange(n)
            assert d.union(a, b) == q.union(a, b)
            assert d.count == q.count
            x, y = rng.randrange(n), rng.randrange(n)
            assert d.connected(x, y) == (q.find(x) == q.find(y))


def test_redundant_connection(load):
    m = load("ex09_union_find")
    assert m.solve([(1, 2), (1, 3), (2, 3)]) == (2, 3)
    assert m.solve([(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)]) == (1, 4)
    rng = random.Random(1619)
    for _ in range(100):
        n = rng.randint(3, 9)
        nodes = list(range(1, n + 1))
        rng.shuffle(nodes)
        edges = [(nodes[i], nodes[rng.randrange(i)]) for i in range(1, n)]   # random tree
        u, v = rng.sample(range(1, n + 1), 2)
        if (u, v) in edges or (v, u) in edges:
            continue
        edges.insert(rng.randrange(len(edges) + 1), (u, v))
        assert m.solve(edges) == m.brute_force(edges)


def test_provinces_and_accounts(load):
    m = load("ex09_union_find")
    assert m.count_provinces([[1, 1, 0], [1, 1, 0], [0, 0, 1]]) == 2
    assert m.count_provinces([[1]]) == 1
    accounts = [["Ann", "a@x", "a2@x"], ["Bob", "b@x"], ["Ann", "a3@x", "a@x"], ["Ann", "solo@x"]]
    assert m.accounts_merge(accounts) == [
        ["Ann", "a2@x", "a3@x", "a@x"], ["Ann", "solo@x"], ["Bob", "b@x"]]
    # a chain of accounts linked only transitively
    chain = [["Z", "1", "2"], ["Z", "3", "4"], ["Z", "2", "3"]]
    assert m.accounts_merge(chain) == [["Z", "1", "2", "3", "4"]]


def test_mst_examples(load):
    m = load("ex09_union_find")
    g = [(0, 1, 1), (1, 2, 2), (0, 2, 3), (2, 3, 4)]
    assert m.kruskal(4, g) == (7, [(0, 1, 1), (1, 2, 2), (2, 3, 4)])
    assert m.prim(4, g) == 7
    assert m.kruskal(4, [(0, 1, 1), (2, 3, 1)]) is None
    assert m.prim(4, [(0, 1, 1), (2, 3, 1)]) is None
    assert m.kruskal(1, []) == (0, []) and m.prim(1, []) == 0


def test_mst_random_against_brute(load):
    m = load("ex09_union_find")
    rng = random.Random(1629)
    for _ in range(150):
        n = rng.randint(1, 6)
        edges = [(rng.randrange(n), rng.randrange(n), rng.randint(-3, 9))
                 for _ in range(rng.randint(0, 9))]
        expected = m.mst_brute(n, edges)
        k = m.kruskal(n, edges)
        assert (k[0] if k else None) == expected == m.prim(n, edges)
        if k:
            assert sum(w for _, _, w in k[1]) == k[0] and len(k[1]) == n - 1
