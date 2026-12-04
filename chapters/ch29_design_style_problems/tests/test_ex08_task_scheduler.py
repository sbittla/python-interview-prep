import random
from collections import Counter

import pytest


@pytest.fixture
def m(load):
    return load("ex08_task_scheduler")


@pytest.mark.parametrize("tasks, n, want", [
    ("AAABBC", 2, 7), ("AAABBB", 2, 8), ("AAABBB", 0, 6), ("ABCDEF", 2, 6),
    ("AAAA", 3, 13), ("", 5, 0), ("A", 100, 1), ("AABB", 1, 4), ("AAABBBCCDDE", 2, 11),
])
def test_least_interval_cases(m, tasks, n, want):
    assert m.least_interval(tasks, n) == want
    assert m.least_interval_sim(tasks, n) == want


def valid_schedule(sched, tasks, n):
    if Counter(c for c in sched if c != "_") != Counter(tasks):
        return False
    last = {}
    for t, c in enumerate(sched):
        if c != "_":
            if c in last and t - last[c] <= n:
                return False
            last[c] = t
    return True


@pytest.mark.parametrize("seed", range(30))
def test_random_formula_sim_and_schedule_agree(m, seed):
    rng = random.Random(seed)
    tasks = "".join(rng.choice("ABCDE"[: rng.randint(1, 5)]) for _ in range(rng.randint(0, 25)))
    n = rng.randint(0, 6)
    want = m.least_interval(tasks, n)
    assert m.least_interval_sim(tasks, n) == want
    sched = m.schedule_order(tasks, n)
    assert len(sched) == want and valid_schedule(sched, tasks, n)


SCHEDULERS = ["JobSchedulerSorted", "JobScheduler"]


@pytest.mark.parametrize("name", SCHEDULERS)
def test_docstring_and_ordering(m, name):
    js = getattr(m, name)()
    js.schedule("backup", 10)
    js.schedule("email", 5)
    js.schedule("report", 10, priority=-1)
    js.schedule("audit", 10)                      # same time and priority as backup: FIFO
    assert js.run_until(9) == [(5, "email")]
    assert js.run_until(10) == [(10, "report"), (10, "backup"), (10, "audit")]
    assert js.run_until(100) == [] and js.pending() == 0


@pytest.mark.parametrize("name", SCHEDULERS)
def test_cancel_and_recurring(m, name):
    js = getattr(m, name)()
    hb = js.schedule("hb", 0, every=4)
    tmp = js.schedule("tmp", 7)
    assert js.cancel(tmp) and not js.cancel(tmp) and not js.cancel(999)
    assert js.run_until(9) == [(0, "hb"), (4, "hb"), (8, "hb")]
    assert js.pending() == 1
    assert js.cancel(hb) and js.pending() == 0 and js.run_until(50) == []


@pytest.mark.parametrize("name", SCHEDULERS)
def test_rejects_non_positive_period(m, name):
    with pytest.raises(ValueError):
        getattr(m, name)().schedule("x", 0, every=0)


def test_cancel_is_lazy_but_pending_is_exact(m):
    js = m.JobScheduler()
    ids = [js.schedule(f"j{i}", i) for i in range(10)]
    for i in ids[::2]:
        js.cancel(i)
    assert js.pending() == 5 and len(js.heap) == 10
    assert [name for _, name in js.run_until(100)] == ["j1", "j3", "j5", "j7", "j9"]


@pytest.mark.parametrize("seed", range(8))
def test_random_ops_heap_matches_sorted(m, seed):
    rng = random.Random(seed)
    a, b = m.JobSchedulerSorted(), m.JobScheduler()
    ids, now = [], 0
    for step in range(200):
        r = rng.random()
        if r < 0.5:
            args = (f"j{step}", now + rng.randint(0, 20), rng.randint(-1, 1),
                    rng.choice([None, None, rng.randint(1, 6)]))
            ida, idb = a.schedule(*args), b.schedule(*args)
            assert ida == idb
            ids.append(ida)
        elif r < 0.7 and ids:
            i = rng.choice(ids)
            assert a.cancel(i) == b.cancel(i)
        else:
            now += rng.randint(0, 8)
            assert a.run_until(now) == b.run_until(now)
        assert a.pending() == b.pending()
