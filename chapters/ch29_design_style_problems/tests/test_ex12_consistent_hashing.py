import pytest

KEYS = [f"key-{i}" for i in range(5000)]
SERVERS = [f"s{i}" for i in range(8)]


@pytest.fixture
def m(load):
    return load("ex12_consistent_hashing")


def test_docstring(m):
    ring = m.HashRing(["a", "b", "c"], vnodes=50)
    assert ring.get_node("user:42") in {"a", "b", "c"}
    with pytest.raises(LookupError):
        m.HashRing([], vnodes=1).get_node("x")


def test_validation_and_unknown_removal(m):
    with pytest.raises(ValueError):
        m.HashRing(["a"], vnodes=0)
    with pytest.raises(KeyError):
        m.HashRing(["a"]).remove_node("b")
    with pytest.raises(LookupError):
        m.ModuloRouter([]).get_node("x")


def test_deterministic_and_order_independent(m):
    r1, r2 = m.HashRing(SERVERS, 20), m.HashRing(SERVERS[::-1], 20)
    assert all(r1.get_node(k) == r2.get_node(k) for k in KEYS[:500])


def test_add_twice_is_noop_and_single_node_owns_all(m):
    ring = m.HashRing(["only"], 5)
    ring.add_node("only")
    assert len(ring.ring) == 5 and {ring.get_node(k) for k in KEYS[:100]} == {"only"}


def test_wraparound_key_goes_to_first_point(m, monkeypatch):
    ring = m.HashRing(["a", "b"], 3)
    monkeypatch.setattr(m, "_h64", lambda text: 2**64 - 1 if text == "edge" else 0)
    assert ring.get_node("edge") == ring.ring[0][1]


def test_adding_node_only_moves_keys_to_it(m):
    old, new = m.HashRing(SERVERS, 100), m.HashRing(SERVERS, 100)
    new.add_node("s8")
    moved = [k for k in KEYS if old.get_node(k) != new.get_node(k)]
    assert all(new.get_node(k) == "s8" for k in moved)
    assert 0.05 < len(moved) / len(KEYS) < 0.2          # about 1/9


def test_removing_node_only_moves_its_keys(m):
    ring = m.HashRing(SERVERS, 100)
    before = {k: ring.get_node(k) for k in KEYS}
    ring.remove_node("s3")
    assert "s3" not in ring.nodes and all(o != "s3" for _, o in ring.ring)
    assert {before[k] for k in KEYS if ring.get_node(k) != before[k]} == {"s3"}


def test_modulo_moves_most_keys(m):
    old, new = m.ModuloRouter(SERVERS), m.ModuloRouter(SERVERS)
    new.add_node("s8")
    assert m.moved_fraction(old, new, KEYS) > 0.8


def test_virtual_nodes_even_out_load(m):
    assert m.load_spread(m.HashRing(SERVERS, 200), KEYS) < 1.3
    assert m.load_spread(m.HashRing(SERVERS, 1), KEYS) > m.load_spread(m.HashRing(SERVERS, 200), KEYS)
