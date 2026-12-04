import pytest

REQS = [("r0", 0, 2), ("r1", 0, 8), ("r2", 0, 2), ("r3", 0, 2)]


def test_examples(load):
    m = load("ex09_batching")
    assert m.one_at_a_time(REQS) == {"r0": 2, "r1": 10, "r2": 12, "r3": 14}
    assert m.static_batching(REQS, 2) == {"r0": 2, "r1": 8, "r2": 10, "r3": 10}
    assert m.continuous_batching(REQS, 2) == {"r0": 2, "r1": 8, "r2": 4, "r3": 6}


def test_stats(load):
    m = load("ex09_batching")
    assert m.stats(REQS, m.static_batching(REQS, 2), 2) == {
        "steps": 10, "mean_latency": 7.5, "max_latency": 10, "utilisation": 0.7}
    assert m.stats(REQS, m.continuous_batching(REQS, 2), 2) == {
        "steps": 8, "mean_latency": 5.0, "max_latency": 8, "utilisation": 0.875}


def test_one_slot_all_equal(load):
    m = load("ex09_batching")
    expected = m.one_at_a_time(REQS)
    assert m.static_batching(REQS, 1) == expected == m.continuous_batching(REQS, 1)


def test_slots_at_least_n(load):
    m = load("ex09_batching")
    assert m.static_batching(REQS, 10) == m.continuous_batching(REQS, 10) == {
        "r0": 2, "r1": 8, "r2": 2, "r3": 2}


def test_late_arrivals_and_idle_gap(load):
    m = load("ex09_batching")
    reqs = [("a", 0, 2), ("b", 10, 1)]
    assert m.continuous_batching(reqs, 2) == {"a": 2, "b": 11}
    assert m.static_batching(reqs, 2) == {"a": 2, "b": 11}
    # a request arriving mid-batch joins at once only with continuous batching
    reqs = [("a", 0, 5), ("b", 1, 1)]
    assert m.continuous_batching(reqs, 2)["b"] == 2
    assert m.static_batching(reqs, 2)["b"] == 6


def test_empty_and_invalid(load):
    m = load("ex09_batching")
    assert m.static_batching([], 2) == {} == m.continuous_batching([], 2)
    assert m.stats([], {}, 2)["steps"] == 0
    with pytest.raises(ValueError):
        m.continuous_batching(REQS, 0)
    with pytest.raises(ValueError):
        m.static_batching([("x", 0, 0)], 1)


def test_continuous_never_worse_on_mixed_load(load):
    m = load("ex09_batching")
    mixed = [(f"q{i:02d}", i // 4, [3, 30, 5, 8, 2, 12][i % 6]) for i in range(24)]
    s = m.stats(mixed, m.static_batching(mixed, 8), 8)
    c = m.stats(mixed, m.continuous_batching(mixed, 8), 8)
    assert c["steps"] <= s["steps"] and c["mean_latency"] < s["mean_latency"]
    assert c["utilisation"] > s["utilisation"]
