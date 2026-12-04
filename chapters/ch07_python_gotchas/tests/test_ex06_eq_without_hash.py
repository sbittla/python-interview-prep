import dataclasses

import pytest


def test_count_unique(load):
    m = load("ex06_eq_without_hash")
    P = m.Point
    assert m.count_unique([P(1, 2), P(1, 2), P(3, 4)]) == 2
    assert m.count_unique([]) == 0
    assert m.count_unique([P(0, 0)] * 5) == 1


def test_hash_contract(load):
    P = load("ex06_eq_without_hash").Point
    assert P(1, 2) == P(1, 2) and hash(P(1, 2)) == hash(P(1, 2))
    assert P(1, 2) != P(2, 1)
    assert P(3, 4) in {P(3, 4)}
    assert {P(1, 2): "a"}[P(1, 2)] == "a"


def test_point_is_immutable(load):
    p = load("ex06_eq_without_hash").Point(1, 2)
    with pytest.raises((dataclasses.FrozenInstanceError, AttributeError)):
        p.x = 5


def test_buggy_point_unhashable(load):
    m = load("ex06_eq_without_hash")
    assert m.BuggyPoint.__hash__ is None
    with pytest.raises(TypeError):
        m.buggy_count_unique([m.BuggyPoint(1, 2)])
