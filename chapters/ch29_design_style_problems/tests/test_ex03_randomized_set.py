import random
from collections import Counter

import pytest


@pytest.fixture
def m(load):
    return load("ex03_randomized_set")


@pytest.mark.parametrize("name", ["RandomizedSetBrute", "RandomizedSetList", "RandomizedSet"])
def test_docstring(m, name):
    s = getattr(m, name)(1)
    assert (s.insert(10), s.insert(10), s.insert(20), s.remove(10), s.remove(99)) == (
        True, False, True, True, False)
    assert s.get_random() == 20


def test_remove_last_and_only_element(m):
    s = m.RandomizedSet()
    s.insert(5)
    assert s.remove(5) and len(s) == 0 and 5 not in s and s.pos == {}
    for v in (1, 2, 3):
        s.insert(v)
    assert s.remove(3)              # removing the current last element
    assert s.items == [1, 2] and s.pos == {1: 0, 2: 1}


def test_empty_get_random_raises(m):
    with pytest.raises(IndexError):
        m.RandomizedSet().get_random()


def test_accepts_rng_instance_and_is_reproducible(m):
    a, b = m.RandomizedSet(random.Random(3)), m.RandomizedSet(3)
    for v in range(10):
        a.insert(v)
        b.insert(v)
    assert [a.get_random() for _ in range(20)] == [b.get_random() for _ in range(20)]


@pytest.mark.parametrize("seed", range(5))
def test_random_ops_match_set(m, seed):
    rng = random.Random(seed)
    s, model = m.RandomizedSet(seed), set()
    for _ in range(2000):
        x = rng.randrange(30)
        if rng.random() < 0.55:
            assert s.insert(x) == (x not in model)
            model.add(x)
        else:
            assert s.remove(x) == (x in model)
            model.discard(x)
        assert sorted(s.items) == sorted(model)
        assert all(s.items[i] == v for v, i in s.pos.items())
        if model:
            assert s.get_random() in model


def test_get_random_is_roughly_uniform(m):
    s = m.RandomizedSet(seed=11)
    for v in range(10):
        s.insert(v)
    for v in (0, 9, 4):
        s.remove(v)
    counts = Counter(s.get_random() for _ in range(35_000))
    assert set(counts) == {1, 2, 3, 5, 6, 7, 8}
    assert all(4_500 < c < 5_500 for c in counts.values())      # expected 5000 each


@pytest.mark.parametrize("seed", range(4))
def test_multiset_matches_counter(m, seed):
    rng = random.Random(seed)
    ms, model = m.RandomizedMultiset(seed), Counter()
    for _ in range(1500):
        x = rng.randrange(6)
        if rng.random() < 0.6:
            assert ms.insert(x) == (model[x] == 0)
            model[x] += 1
        else:
            assert ms.remove(x) == (model[x] > 0)
            if model[x]:
                model[x] -= 1
        assert Counter(ms.items) == +model
        for v, idxs in ms.idx.items():
            assert idxs and all(ms.items[i] == v for i in idxs)


def test_multiset_weights_copies(m):
    ms = m.RandomizedMultiset(seed=2)
    for v in (1, 1, 1, 2):
        ms.insert(v)
    counts = Counter(ms.get_random() for _ in range(20_000))
    assert 2.6 < counts[1] / counts[2] < 3.4
