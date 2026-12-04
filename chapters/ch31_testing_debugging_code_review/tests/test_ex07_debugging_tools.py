import logging
import sys

import pytest

M = "ex07_debugging_tools"


def test_apply_orders_happy_and_returns(load):
    m = load(M)
    assert m.apply_orders({"pen": 2}, [("pen", 1), ("pen", -3)]) == {"pen": 4}
    assert m.apply_orders({}, []) == {}


@pytest.mark.parametrize("orders, match", [
    ([("pen", 3)], "only 2 pen left"),
    ([("ink", 1)], "only 0 ink left"),
    ([("pen", 0)], "non-zero int"),
    ([("pen", 1.5)], "non-zero int"),
])
def test_apply_orders_rejects(load, orders, match):
    with pytest.raises(ValueError, match=match):
        load(M).apply_orders({"pen": 2}, orders)


def test_apply_orders_does_not_mutate_input(load):
    stock = {"pen": 2}
    load(M).apply_orders(stock, [("pen", 1)])
    assert stock == {"pen": 2}


def test_capture_logs_levels_and_restores_logger(load):
    m = load(M)
    before = (m.log.level, m.log.propagate, list(m.log.handlers))
    lines = m.capture_logs(m.apply_orders_buggy, {"a": 1}, [("a", 2)])
    assert lines == ["DEBUG inventory: order 0: a -2 -> -1 left"]
    assert m.capture_logs(m.apply_orders_buggy, {"a": 1}, [("a", 2)], level=logging.INFO) == []
    assert (m.log.level, m.log.propagate, list(m.log.handlers)) == before


def test_pdb_transcript_shows_values_without_paths(load):
    m = load(M)
    lines = m.pdb_transcript(m._mean_of_evens, ([1, 2, 3, 4],),
                             ["n", "n", "p evens, total", "c"])
    text = "\n".join(lines)
    assert "([2, 4], 6)" in text
    assert "ex07_debugging_tools.py(" in text
    assert ":\\" not in text and "/" not in text.split("->")[0]


def test_snapshot_breakpoints_records_copies_and_restores_hook(load):
    m = load(M)
    old = sys.breakpointhook
    snaps = m.snapshot_breakpoints(m.apply_orders_buggy, {"a": 1}, [("a", 1), ("a", 1)], True)
    assert sys.breakpointhook is old
    assert [s[0] for s in snaps] == ["apply_orders_buggy"] * 2
    assert [s[1]["stock"]["a"] for s in snaps] == [0, -1]   # deep copies, not the final dict
