from collections import Counter, defaultdict


def make_index():
    return defaultdict(list, {"cat": [1, 3], "dog": [2], "eel": []})


def test_count_hits_does_not_insert(load):
    m = load("ex12_collections_surprises")
    index = make_index()
    assert m.count_hits(index, ["cat", "cow", "emu", "dog", "eel"]) == 2
    assert sorted(index) == ["cat", "dog", "eel"]
    assert m.count_hits(index, []) == 0


def test_remaining_stock_keeps_zero_and_negative(load):
    m = load("ex12_collections_surprises")
    stock = Counter(apple=2, pear=1, plum=5)
    orders = Counter(apple=2, pear=3, kiwi=1)
    out = m.remaining_stock(stock, orders)
    assert dict(out) == {"apple": 0, "pear": -2, "plum": 5, "kiwi": -1}
    assert stock == Counter(apple=2, pear=1, plum=5)          # caller's Counter untouched
    assert out is not stock


def test_remaining_stock_empty(load):
    m = load("ex12_collections_surprises")
    assert dict(m.remaining_stock(Counter(), Counter())) == {}
    assert dict(m.remaining_stock(Counter(a=1), Counter())) == {"a": 1}


def test_buggy_versions(load):
    m = load("ex12_collections_surprises")
    index = make_index()
    m.buggy_count_hits(index, ["cow"])
    assert "cow" in index                                      # phantom key
    left = m.buggy_remaining_stock(Counter(apple=2, pear=1), Counter(apple=2, pear=3))
    assert dict(left) == {}
