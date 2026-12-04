import random

import pytest

CLASSES = ["LRUCacheBrute", "LRUCacheTicks", "LRUCacheOrdered", "LRUCache"]


@pytest.fixture
def m(load):
    return load("ex01_lru_cache")


class ModelLRU:
    """Reference: a list ordered LRU -> MRU."""

    def __init__(self, cap):
        self.cap, self.items = cap, []

    def get(self, k):
        for i, (key, v) in enumerate(self.items):
            if key == k:
                self.items.append(self.items.pop(i))
                return v
        return -1

    def put(self, k, v):
        self.items = [(key, val) for key, val in self.items if key != k] + [(k, v)]
        if len(self.items) > self.cap:
            self.items.pop(0)


@pytest.mark.parametrize("name", CLASSES)
def test_docstring_sequence(m, name):
    c = getattr(m, name)(2)
    c.put(1, "a")
    c.put(2, "b")
    assert c.get(1) == "a"
    c.put(3, "c")                      # evicts 2
    assert c.get(2) == -1
    assert c.keys_lru_to_mru() == [1, 3]


@pytest.mark.parametrize("name", CLASSES)
def test_put_existing_key_updates_and_refreshes(m, name):
    c = getattr(m, name)(2)
    c.put("a", 1)
    c.put("b", 2)
    c.put("a", 10)                     # update: a becomes MRU, size stays 2
    c.put("c", 3)                      # evicts b, not a
    assert c.get("a") == 10 and c.get("b") == -1 and c.get("c") == 3


@pytest.mark.parametrize("name", CLASSES)
def test_get_miss_does_not_change_order(m, name):
    c = getattr(m, name)(2)
    c.put(1, 1)
    c.put(2, 2)
    assert c.get(99) == -1
    assert c.keys_lru_to_mru() == [1, 2]


@pytest.mark.parametrize("name", CLASSES)
def test_capacity_one(m, name):
    c = getattr(m, name)(1)
    c.put("x", 1)
    c.put("y", 2)
    assert c.get("x") == -1 and c.get("y") == 2 and c.keys_lru_to_mru() == ["y"]


@pytest.mark.parametrize("name", CLASSES)
def test_falsy_values_are_stored(m, name):
    c = getattr(m, name)(2)
    c.put("z", 0)
    c.put("n", None)
    assert c.get("z") == 0 and c.get("n") is None


@pytest.mark.parametrize("name", ["LRUCacheOrdered", "LRUCache"])
def test_rejects_non_positive_capacity(m, name):
    with pytest.raises(ValueError):
        getattr(m, name)(0)


def test_linked_list_stays_consistent(m):
    c = m.LRUCache(3)
    for k in range(10):
        c.put(k, k)
        c.get(k - 2)
    assert len(c) == 3 == len(c.keys_lru_to_mru())
    # walk backwards from the tail sentinel too
    back, node = [], c.tail.prev
    while node is not c.head:
        back.append(node.key)
        node = node.prev
    assert back[::-1] == c.keys_lru_to_mru()


@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize("name", CLASSES)
def test_random_ops_match_model(m, name, seed):
    rng = random.Random(seed)
    cap = rng.randint(1, 5)
    model, c = ModelLRU(cap), getattr(m, name)(cap)
    for step in range(400):
        k = rng.randrange(8)
        if rng.random() < 0.5:
            assert c.get(k) == model.get(k), step
        else:
            c.put(k, step)
            model.put(k, step)
        assert c.keys_lru_to_mru() == [k for k, _ in model.items]
