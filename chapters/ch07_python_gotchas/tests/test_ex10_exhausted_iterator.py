import pytest


@pytest.mark.parametrize("make", [list, tuple, iter, lambda xs: (x for x in xs)])
def test_any_iterable(load, make):
    assert load("ex10_exhausted_iterator").summary(make([3, 1, 2])) == (1, 3, 2.0)


def test_single_value_and_negatives(load):
    m = load("ex10_exhausted_iterator")
    assert m.summary([5]) == (5, 5, 5.0)
    assert m.summary(map(int, ["-4", "0", "4"])) == (-4, 4, 0.0)


def test_empty_raises(load):
    m = load("ex10_exhausted_iterator")
    with pytest.raises(ValueError):
        m.summary([])
    with pytest.raises(ValueError):
        m.summary(iter([]))


def test_generator_consumed_once(load):
    pulled = []

    def gen():
        for x in (4, 9, 1):
            pulled.append(x)
            yield x

    assert load("ex10_exhausted_iterator").summary(gen()) == (1, 9, 14 / 3)
    assert pulled == [4, 9, 1]


def test_buggy_fails_on_generator(load):
    m = load("ex10_exhausted_iterator")
    assert m.buggy_summary([3, 1, 2]) == (1, 3, 2.0)
    with pytest.raises(ValueError):
        m.buggy_summary(x for x in [3, 1, 2])
