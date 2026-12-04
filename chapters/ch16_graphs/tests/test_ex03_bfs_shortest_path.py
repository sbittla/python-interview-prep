import random

ADJ = {
    "A": ["B", "C"], "B": ["A", "D", "E"], "C": ["A", "D"], "D": ["B", "C", "F"],
    "E": ["B", "F", "G"], "F": ["D", "E"], "G": ["E"], "Z": [],
}


def test_examples(load):
    m = load("ex03_bfs_shortest_path")
    adj = {"A": ["B", "C"], "B": ["A", "D"], "C": ["A", "D"], "D": ["B", "C"]}
    assert m.solve(adj, "A", "D") == ["A", "B", "D"]
    assert m.bfs_layers(adj, "A") == [["A"], ["B", "C"], ["D"]]


def test_edge_cases(load):
    m = load("ex03_bfs_shortest_path")
    assert m.solve(ADJ, "A", "G") == ["A", "B", "E", "G"]
    assert m.solve(ADJ, "A", "A") == ["A"]
    assert m.solve(ADJ, "A", "Z") == []           # unreachable
    assert m.solve(ADJ, "A", "missing") == []     # not in graph at all
    assert m.bfs_layers(ADJ, "Z") == [["Z"]]


def _is_path(adj, path):
    return all(b in adj[a] for a, b in zip(path, path[1:]))


def test_random_against_brute(load):
    m = load("ex03_bfs_shortest_path")
    rng = random.Random(1603)
    for _ in range(200):
        n = rng.randint(1, 8)
        adj = {u: [] for u in range(n)}
        for _ in range(rng.randint(0, 12)):
            u, v = rng.randrange(n), rng.randrange(n)
            if u != v and v not in adj[u]:
                adj[u].append(v)
                adj[v].append(u)
        s, t = rng.randrange(n), rng.randrange(n)
        p = m.solve(adj, s, t)
        assert len(p) == len(m.brute_force(adj, s, t)) == len(m.bfs_with_paths(adj, s, t))
        if p:
            assert p[0] == s and p[-1] == t and _is_path(adj, p)
            layers = m.bfs_layers(adj, s)
            assert t in layers[len(p) - 1]        # distance agrees with the layers
