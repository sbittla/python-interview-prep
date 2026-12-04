import pytest

CASES = [
    ([1, [2, [3, (4, 5)]], "ab"], [1, 2, 3, 4, 5, "ab"]),
    ([], []),
    ([[], [[]]], []),
    (7, [7]),
    ("text", ["text"]),
    ([b"x", ("y",)], [b"x", "y"]),
]


@pytest.mark.parametrize("value, expected", CASES)
@pytest.mark.parametrize("fn", ["flatten", "flatten_iterative", "flatten_eager"])
def test_flatten_variants(load, fn, value, expected):
    m = load("ex04_flatten")
    assert list(getattr(m, fn)(value)) == expected


def test_iterative_handles_deep_nesting(load):
    m = load("ex04_flatten")
    deep = [1]
    for _ in range(10_000):
        deep = [deep, 2]
    out = list(m.flatten_iterative(deep))
    assert out[0] == 1 and len(out) == 10_001


class TrackingList(list):
    """A list that records every item handed out by its iterator."""

    def __init__(self, items, log):
        super().__init__(items)
        self.log = log

    def __iter__(self):
        for item in super().__iter__():
            self.log.append(item)
            yield item


@pytest.mark.parametrize("fn", ["flatten", "flatten_iterative"])
def test_lazy(load, fn):
    m = load("ex04_flatten")
    log = []
    data = TrackingList([TrackingList([1, 2], log), TrackingList(range(3, 1000), log)], log)
    gen = getattr(m, fn)(data)
    assert next(gen) == 1
    assert 3 not in log            # the second sub-list was never touched
    assert next(gen) == 2
    assert next(gen) == 3 and 4 not in log


def test_recursive_hits_recursion_limit(load):
    m = load("ex04_flatten")
    with pytest.raises(RecursionError):
        list(m.flatten(m.deeply_nested(5000)))
    assert list(m.flatten_iterative(m.deeply_nested(5000))) == [42]
