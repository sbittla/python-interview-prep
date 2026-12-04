import sys

import pytest

# ExceptionGroup and except* are Python 3.11+; the module does not even compile on 3.10.
pytestmark = pytest.mark.skipif(sys.version_info < (3, 11), reason="needs Python 3.11+")

MIXED = [
    {"id": 1, "amount": 5},
    {"amount": 3},
    {"id": 3, "amount": -1},
    {"id": 4, "amount": "ten"},
    {"id": 5, "amount": -2},
]


def test_all_valid(load):
    m = load("ex04_exception_groups")
    good = [{"id": 1, "amount": 5}, {"id": 2, "amount": 0.5}, {"id": 3, "amount": 0}]
    assert m.validate_records(good) == good
    assert m.validate_records([]) == []
    assert m.triage(good) == {"valid": 3, "KeyError": [], "ValueError": [], "TypeError": []}


def test_group_contains_every_failure_once(load):
    m = load("ex04_exception_groups")
    with pytest.raises(ExceptionGroup) as info:
        m.validate_records(MIXED)
    group = info.value
    assert group.message == "invalid records"
    assert [type(e).__name__ for e in group.exceptions] == [
        "KeyError", "ValueError", "TypeError", "ValueError"]
    assert [e.__notes__ for e in group.exceptions] == [
        ["record #1"], ["record #2"], ["record #3"], ["record #4"]]


def test_triage_buckets(load):
    m = load("ex04_exception_groups")
    assert m.triage(MIXED) == {"valid": 0, "KeyError": ["record #1"],
                               "ValueError": ["record #2", "record #4"],
                               "TypeError": ["record #3"]}


@pytest.mark.parametrize("record, kind", [
    ({"id": 1}, TypeError),                       # missing amount -> None
    ({"id": 1, "amount": True}, TypeError),       # bool is not a number here
    ({"id": 1, "amount": None}, TypeError),
    ({"id": 1, "amount": -0.01}, ValueError),
    ({"amount": "x"}, KeyError),                  # id checked first
])
def test_single_record_failures(load, record, kind):
    m = load("ex04_exception_groups")
    with pytest.raises(ExceptionGroup) as info:
        m.validate_records([record])
    (only,) = info.value.exceptions
    assert type(only) is kind and only.__notes__ == ["record #0"]


def test_split_demo(load):
    m = load("ex04_exception_groups")
    group = ExceptionGroup("g", [ValueError(1), KeyError(2), ValueError(3)])
    assert m.split_demo(group) == (["ValueError", "ValueError"], ["KeyError"])
    assert m.split_demo(ExceptionGroup("g", [KeyError(1)])) == ([], ["KeyError"])
    assert m.split_demo(ExceptionGroup("g", [ValueError(1)])) == (["ValueError"], [])


def test_unhandled_categories_propagate(load):
    m = load("ex04_exception_groups")
    with pytest.raises(ExceptionGroup) as info:
        try:
            m.validate_records(MIXED)
        except* ValueError:
            pass
    assert sorted(type(e).__name__ for e in info.value.exceptions) == ["KeyError", "TypeError"]
