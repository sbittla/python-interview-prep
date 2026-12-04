import random
import sys

import pytest


def test_examples(load):
    m = load("ex08_course_schedule")
    assert m.solve(4, [(1, 0), (2, 0), (3, 1), (3, 2)]) == [0, 1, 2, 3]
    assert m.solve(2, [(0, 1), (1, 0)]) == []


@pytest.mark.parametrize("n, pre, ok", [
    (3, [], True),
    (1, [(0, 0)], False),                 # self-prerequisite
    (3, [(0, 1), (1, 2), (2, 0)], False),
    (5, [(1, 0), (2, 1), (4, 3)], True),  # two chains
])
def test_can_finish(load, n, pre, ok):
    m = load("ex08_course_schedule")
    assert m.can_finish(n, pre) is ok
    assert bool(m.topo_dfs(n, pre)) is ok
    assert bool(m.brute_force(n, pre)) is ok


def test_direction_matters(load):
    m = load("ex08_course_schedule")
    assert m.solve(2, [(0, 1)]) == [1, 0]        # 1 must come before 0


def test_random_orders_valid(load):
    m = load("ex08_course_schedule")
    rng = random.Random(1608)
    for _ in range(300):
        n = rng.randint(1, 9)
        pre = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 12))]
        kahn, dfs, brute = m.solve(n, pre), m.topo_dfs(n, pre), m.brute_force(n, pre)
        assert bool(kahn) == bool(dfs) == bool(brute)
        for order in (kahn, dfs, brute):
            if order:
                assert m.is_valid_order(n, pre, order)


def test_dfs_restores_recursion_limit(load):
    m = load("ex08_course_schedule")
    before = sys.getrecursionlimit()
    n = 2000
    order = m.topo_dfs(n, [(i + 1, i) for i in range(n - 1)])
    assert order == list(range(n))
    assert sys.getrecursionlimit() == before
