import math
import random

NAME = "ex081_ratio_queries"


def close(a, b):
    return len(a) == len(b) and all(math.isclose(x, y, rel_tol=1e-9) for x, y in zip(a, b))


def test_examples(load):
    m = load(NAME)
    facts = [("usd", "eur", 0.5), ("eur", "gbp", 0.8)]
    assert close(m.solve(facts, [("usd", "gbp"), ("gbp", "usd"), ("usd", "jpy")]), [0.4, 2.5, -1.0])
    assert m.solve([("a", "b", 2.0)], [("a", "a"), ("z", "z")]) == [1.0, -1.0]


def test_edge_cases(load):
    m = load(NAME)
    facts = [("a", "b", 2.0), ("c", "d", 3.0)]
    queries = [("a", "c"), ("d", "c"), ("b", "a"), ("x", "a"), ("b", "b")]
    expected = [-1.0, 1 / 3, 0.5, -1.0, 1.0]
    assert close(m.solve(facts, queries), expected)
    assert close(m.minimal(facts, queries), expected)
    assert m.solve([], [("a", "a")]) == [-1.0]


def test_long_chain(load):
    m = load(NAME)
    chain = [(f"n{i}", f"n{i + 1}", 1.0001) for i in range(20_000)]
    got = m.solve(chain, [("n0", "n20000"), ("n20000", "n0")])
    assert close(got, [1.0001 ** 20_000, 1.0001 ** -20_000])


def test_random_matches_bfs_and_minimal(load):
    m = load(NAME)
    rng = random.Random(81)
    for _ in range(200):
        n = rng.randint(1, 8)
        names = [f"v{i}" for i in range(n)]
        value = {v: rng.choice([0.5, 1.0, 2.0, 3.0, 5.0]) for v in names}
        facts = []
        for _ in range(rng.randint(0, 10)):
            a, b = rng.choice(names), rng.choice(names)
            if a != b:
                facts.append((a, b, value[a] / value[b]))
        queries = [(rng.choice(names + ["zz"]), rng.choice(names + ["zz"])) for _ in range(8)]
        expected = m.bfs_per_query(facts, queries)
        assert close(m.solve(facts, queries), expected)
        assert close(m.minimal(facts, queries), expected)
