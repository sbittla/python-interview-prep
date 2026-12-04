import heapq
import random
from itertools import count, islice

import pytest

VARIANTS = ["merge_sorted", "merge_scan", "merge_concat_sort"]


@pytest.mark.parametrize("fn", VARIANTS)
@pytest.mark.parametrize("streams", [
    ([1, 4, 7], [2, 5], [3, 6, 9]),
    (),
    ([], [], []),
    ([5],),
    ([1, 1, 2], [1, 2, 2]),
    ([-3, 0], [-5, 10]),
])
def test_variants(load, fn, streams):
    m = load("ex11_merge_sorted_streams")
    assert list(getattr(m, fn)(*streams)) == sorted(x for s in streams for x in s)


def test_random_against_heapq(load):
    m = load("ex11_merge_sorted_streams")
    rng = random.Random(23)
    for _ in range(50):
        streams = [sorted(rng.randrange(20) for _ in range(rng.randrange(6)))
                   for _ in range(rng.randrange(1, 6))]
        assert list(m.merge_sorted(*streams)) == list(heapq.merge(*streams))


@pytest.mark.parametrize("fn", ["merge_sorted", "merge_scan"])
def test_stable_and_never_compares_items(load, fn):
    m = load("ex11_merge_sorted_streams")
    a = [{"t": 1, "src": "a"}, {"t": 3, "src": "a"}]
    b = [{"t": 1, "src": "b"}, {"t": 2, "src": "b"}]
    out = list(getattr(m, fn)(a, b, key=lambda r: r["t"]))
    assert [(r["t"], r["src"]) for r in out] == [(1, "a"), (1, "b"), (2, "b"), (3, "a")]


@pytest.mark.parametrize("fn", ["merge_sorted", "merge_scan"])
def test_lazy_on_infinite(load, fn):
    m = load("ex11_merge_sorted_streams")
    evens, odds = (2 * n for n in count()), (2 * n + 1 for n in count())
    assert list(islice(getattr(m, fn)(evens, odds), 7)) == list(range(7))


def test_pulls_one_ahead_per_stream(load):
    m = load("ex11_merge_sorted_streams")
    pulled = []

    def stream(name, values):
        for v in values:
            pulled.append(name)
            yield v

    gen = m.merge_sorted(stream("a", [1, 2, 3]), stream("b", [10, 20]))
    assert next(gen) == 1
    assert sorted(pulled) == ["a", "b"]    # only the k heads; paused at yield before refilling
    assert next(gen) == 2 and sorted(pulled) == ["a", "a", "b"]
