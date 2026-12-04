import random

import pytest

CLASSES = ["TimeMapBrute", "TimeMapBackward", "TimeMap"]


@pytest.fixture
def m(load):
    return load("ex06_time_based_kv")


@pytest.mark.parametrize("name", CLASSES)
def test_docstring(m, name):
    tm = getattr(m, name)()
    tm.set("cfg", "v1", 10)
    tm.set("cfg", "v2", 20)
    assert [tm.get("cfg", t) for t in (5, 10, 15, 99)] == ["", "v1", "v1", "v2"]
    assert tm.get("missing", 10) == ""


def test_strict_set_rejects_old_or_equal_timestamp(m):
    tm = m.TimeMap()
    tm.set("k", "a", 5)
    for t in (5, 4):
        with pytest.raises(ValueError):
            tm.set("k", "b", t)
    assert tm.get("k", 5) == "a"


def test_reads_do_not_create_keys(m):
    tm = m.TimeMap()
    tm.get("ghost", 1)
    assert tm.history("ghost", 0, 10) == []
    assert "ghost" not in tm.times and "ghost" not in tm.values


def test_set_any_order_and_history(m):
    tm = m.TimeMap()
    for t, v in [(5, "a"), (1, "b"), (3, "c"), (3, "C")]:
        tm.set_any_order("k", v, t)
    assert tm.history("k", 0, 100) == [(1, "b"), (3, "C"), (5, "a")]
    assert tm.history("k", 2, 4) == [(3, "C")] and tm.history("k", 6, 9) == []
    assert [tm.get("k", t) for t in (0, 1, 2, 3, 4, 5)] == ["", "b", "b", "C", "C", "a"]


@pytest.mark.parametrize("seed", range(6))
def test_random_against_model(m, seed):
    rng = random.Random(seed)
    model = {}                                  # key -> {ts: value}
    fast, brute, back = m.TimeMap(), m.TimeMapBrute(), m.TimeMapBackward()
    clock = 0
    for _ in range(500):
        key = rng.choice("abc")
        if rng.random() < 0.4:
            clock += rng.randint(1, 3)
            v = f"v{clock}"
            for tm in (fast, brute, back):
                tm.set(key, v, clock)
            model.setdefault(key, {})[clock] = v
        else:
            t = rng.randint(0, clock + 2)
            older = [ts for ts in model.get(key, {}) if ts <= t]
            want = model[key][max(older)] if older else ""
            assert fast.get(key, t) == brute.get(key, t) == back.get(key, t) == want
    for key, versions in model.items():
        assert fast.history(key, 0, clock) == sorted(versions.items())


@pytest.mark.parametrize("seed", range(4))
def test_any_order_against_model(m, seed):
    rng = random.Random(seed)
    tm, model = m.TimeMap(), {}
    for i in range(300):
        t = rng.randint(1, 50)
        tm.set_any_order("k", f"x{i}", t)
        model[t] = f"x{i}"
        q = rng.randint(0, 55)
        older = [ts for ts in model if ts <= q]
        assert tm.get("k", q) == (model[max(older)] if older else "")
