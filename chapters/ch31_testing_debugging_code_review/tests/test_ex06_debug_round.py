import random

import pytest

M = "ex06_debug_round"


@pytest.mark.parametrize("intervals, expected", [
    ([], []),
    ([(1, 3)], [(1, 3)]),
    ([(1, 10), (2, 3)], [(1, 10)]),                 # the regression case from ddmin
    ([(5, 6), (1, 2), (2, 4)], [(1, 4), (5, 6)]),   # unsorted, touching
    ([(1, 2), (3, 4)], [(1, 2), (3, 4)]),           # adjacent integers do not touch
    ([(1, 5), (1, 5)], [(1, 5)]),
    ([(0, 0), (0, 0)], [(0, 0)]),
])
def test_merge_intervals(load, intervals, expected):
    m = load(M)
    assert m.merge_intervals(intervals) == expected
    assert m.merge_oracle(intervals) == expected


def test_reproduce_reports_bug(load):
    m = load(M)
    ok, got, expected = m.reproduce(m.merge_intervals_buggy, m.REPORTED_CASE)
    assert not ok and got != expected
    assert m.reproduce(m.merge_intervals, m.REPORTED_CASE)[0]


def test_ddmin_finds_one_minimal_case(load):
    m = load(M)

    def fails(case):
        return not m.reproduce(m.merge_intervals_buggy, case)[0]

    minimal = m.ddmin(m.REPORTED_CASE, fails)
    assert fails(minimal)
    assert len(minimal) == 2
    for i in range(len(minimal)):                   # 1-minimal: drop any one item and it passes
        assert not fails(minimal[:i] + minimal[i + 1:])


def test_ddmin_generic_and_needs_failing_input(load):
    m = load(M)
    assert m.ddmin(list(range(20)), lambda xs: 7 in xs and 13 in xs) == [7, 13]
    with pytest.raises(ValueError):
        m.ddmin([1, 2], lambda xs: False)


def test_random_agreement(load):
    m = load(M)
    assert all(m.agrees_with_oracle(m.merge_intervals, s, 200) is None for s in range(3))
    assert m.agrees_with_oracle(m.merge_intervals_buggy, 0) is not None


def test_input_not_mutated(load):
    m = load(M)
    data = [(3, 4), (1, 2)]
    m.merge_intervals(data)
    assert data == [(3, 4), (1, 2)]
