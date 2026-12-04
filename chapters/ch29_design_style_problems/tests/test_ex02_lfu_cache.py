import random

import pytest

CLASSES = ["LFUCacheBrute", "LFUCacheHeap", "LFUCache"]


@pytest.fixture
def m(load):
    return load("ex02_lfu_cache")


class ModelLFU:
    """Reference: evict min (freq, last-use tick)."""

    def __init__(self, cap):
        self.cap, self.tick, self.e = cap, 0, {}

    def get(self, k):
        if k not in self.e:
            return -1
        self.tick += 1
        v, f, _ = self.e[k]
        self.e[k] = (v, f + 1, self.tick)
        return v

    def put(self, k, v):
        if self.cap == 0:
            return
        self.tick += 1
        if k in self.e:
            self.e[k] = (v, self.e[k][1] + 1, self.tick)
            return
        if len(self.e) == self.cap:
            del self.e[min(self.e, key=lambda x: self.e[x][1:])]
        self.e[k] = (v, 1, self.tick)


@pytest.mark.parametrize("name", CLASSES)
def test_docstring(m, name):
    c = getattr(m, name)(2)
    c.put(1, 1)
    c.put(2, 2)
    assert c.get(1) == 1
    c.put(3, 3)
    assert (c.get(2), c.get(3)) == (-1, 3)


@pytest.mark.parametrize("name", CLASSES)
def test_tie_broken_by_recency(m, name):
    c = getattr(m, name)(2)
    c.put("a", 1)
    c.put("b", 2)                   # both freq 1; a is older
    c.put("c", 3)
    assert c.get("a") == -1 and c.get("b") == 2


@pytest.mark.parametrize("name", CLASSES)
def test_put_update_counts_as_use(m, name):
    c = getattr(m, name)(2)
    c.put("a", 1)
    c.put("b", 2)
    c.put("a", 10)                  # freq(a) = 2
    c.put("c", 3)                   # evicts b
    assert c.get("a") == 10 and c.get("b") == -1


@pytest.mark.parametrize("name", CLASSES)
def test_capacity_zero(m, name):
    c = getattr(m, name)(0)
    c.put("x", 1)
    assert c.get("x") == -1


def test_buckets_and_min_freq(m):
    c = m.LFUCache(3)
    for k in "abc":
        c.put(k, k)
    c.get("a"); c.get("a"); c.get("b")
    assert c.snapshot() == {1: ["c"], 2: ["b"], 3: ["a"]} and c.min_freq == 1
    c.get("c")                      # last key of bucket 1 touched -> min_freq 2
    assert c.min_freq == 2 and 1 not in c.snapshot()
    c.put("d", "d")                 # evicts b (freq 2, older than c)
    assert c.get("b") == -1 and c.min_freq == 1


@pytest.mark.parametrize("seed", range(6))
@pytest.mark.parametrize("name", CLASSES)
def test_random_ops_match_model(m, name, seed):
    rng = random.Random(seed)
    cap = rng.randint(0, 4)
    model, c = ModelLFU(cap), getattr(m, name)(cap)
    for step in range(500):
        k = rng.randrange(7)
        if rng.random() < 0.5:
            assert c.get(k) == model.get(k), step
        else:
            c.put(k, step)
            model.put(k, step)
    for k in range(7):
        assert c.get(k) == model.get(k)
