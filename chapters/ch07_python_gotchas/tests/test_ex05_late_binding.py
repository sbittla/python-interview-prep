import pytest


def test_multipliers(load):
    fs = load("ex05_late_binding").make_multipliers(4)
    assert [f(10) for f in fs] == [0, 10, 20, 30]
    assert [f(-1) for f in fs] == [0, -1, -2, -3]


def test_zero_multipliers(load):
    assert load("ex05_late_binding").make_multipliers(0) == []


def test_counter_sequence_and_independence(load):
    m = load("ex05_late_binding")
    c1, c2 = m.make_counter(), m.make_counter()
    assert [c1(), c1(), c1()] == [1, 2, 3]
    assert c2() == 1                      # each counter has its own cell


def test_buggy_versions(load):
    m = load("ex05_late_binding")
    assert [f(10) for f in m.buggy_make_multipliers(3)] == [20, 20, 20]
    with pytest.raises(UnboundLocalError):
        m.buggy_make_counter()()
