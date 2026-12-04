import pickle
import sys
import types
from collections import OrderedDict

import pytest


@pytest.fixture(autouse=True)
def importable_parents(monkeypatch):
    # The `load` fixture registers the module as "<chapter>.<target>.ex10_pickle_shelve".
    # pickle stores classes and functions by that dotted name and re-imports it, which needs
    # the two parent packages in sys.modules; register empty placeholders for the test.
    chapter = "ch26_exceptions_stdlib_files"
    for name in (chapter, f"{chapter}.solutions", f"{chapter}.exercises"):
        if name not in sys.modules:
            monkeypatch.setitem(sys.modules, name, types.ModuleType(name))


@pytest.mark.parametrize("obj", [
    {"a": [1, 2], "b": (3, 4)}, {1, 2, 3}, frozenset({"x"}), b"\x00\xff", None, 3.5, "",
    [[1], [2, [3]]],
])
def test_roundtrip_equal_but_new(load, obj):
    m = load("ex10_pickle_shelve")
    copy = m.roundtrip(obj)
    assert copy == obj
    if isinstance(obj, (dict, list, set)):
        assert copy is not obj


def test_roundtrip_dataclass_and_shared_refs(load):
    m = load("ex10_pickle_shelve")
    assert m.roundtrip(m.Point(1, 2)) == m.Point(1, 2)
    inner = [1]
    copy = m.roundtrip([inner, inner])
    assert copy[0] is copy[1]                      # pickle keeps shared references


def test_unsafe_load_runs_code(load):
    m = load("ex10_pickle_shelve")
    assert m.unsafe_load_runs_code() == ["payload ran", "loads returned 'payload ran'"]
    assert m.unsafe_load_runs_code() == ["payload ran", "loads returned 'payload ran'"]  # resets


def test_restricted_unpickler_allows_plain_data(load):
    m = load("ex10_pickle_shelve")
    data = {"k": [1, 2.5, "x", (True, None)], "s": {1, 2}, "f": frozenset({3})}
    assert m.safe_loads(pickle.dumps(data)) == data
    assert m.safe_loads(pickle.dumps(data, protocol=0)) == data


def test_restricted_unpickler_blocks_globals(load):
    m = load("ex10_pickle_shelve")
    m.CALLS.clear()
    with pytest.raises(pickle.UnpicklingError, match="record_call"):
        m.safe_loads(pickle.dumps(m.Tracer()))
    assert m.CALLS == []                            # payload never ran
    with pytest.raises(pickle.UnpicklingError, match="OrderedDict"):
        m.safe_loads(pickle.dumps(OrderedDict(a=1)))
    with pytest.raises(pickle.UnpicklingError, match="Point"):
        m.safe_loads(pickle.dumps(m.Point(1, 2)))


def test_shelve_demo(load, tmp_path):
    m = load("ex10_pickle_shelve")
    keys, grace = m.shelve_demo(tmp_path)
    assert keys == ["ada", "grace"]
    assert grace == {"lang": "cobol", "level": 5}
    assert m.shelve_demo(tmp_path) == (keys, grace)     # reopen/overwrite is fine
