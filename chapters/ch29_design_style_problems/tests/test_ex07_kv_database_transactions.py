import random

import pytest


@pytest.fixture
def m(load):
    return load("ex07_kv_database_transactions")


def test_docstring(m):
    assert m.run(["SET a 10", "BEGIN", "SET a 20", "GET a", "ROLLBACK", "GET a", "END"]) == ["20", "10"]


def test_no_transaction_messages(m):
    assert m.run(["ROLLBACK", "COMMIT", "BEGIN", "COMMIT", "COMMIT"]) == ["NO TRANSACTION"] * 3


def test_nested_commit_then_outer_rollback_undoes_everything(m):
    out = m.run(["SET x 1", "BEGIN", "SET x 2", "BEGIN", "SET x 3", "DELETE y", "COMMIT",
                 "GET x", "ROLLBACK", "GET x"])
    assert out == ["3", "1"]


def test_delete_and_count_inside_transactions(m):
    out = m.run(["SET a 1", "SET b 1", "BEGIN", "DELETE a", "COUNT 1", "SET c 1", "COUNT 1",
                 "ROLLBACK", "COUNT 1", "GET c", "GET a"])
    assert out == ["1", "2", "2", "NULL", "1"]


def test_same_key_written_many_times_in_one_txn(m):
    out = m.run(["SET k v0", "BEGIN", "SET k v1", "SET k v2", "DELETE k", "SET k v3",
                 "ROLLBACK", "GET k", "COUNT v3", "COUNT v0"])
    assert out == ["v0", "0", "1"]


def test_end_stops_and_errors_reported(m):
    assert m.run(["SET", "FROB", "GET a b", "END", "GET a"]) == ["ERROR: SET", "ERROR: FROB", "ERROR: GET"]
    assert m.run(["", "  ", "get a"]) == ["NULL"]          # blank lines skipped, case-insensitive


def test_begin_is_o1_no_copy(m):
    db = m.Database()
    for i in range(1000):
        db.set(f"k{i}", "v")
    db.begin()
    assert db.undo == [{}]                       # nothing copied at BEGIN
    db.set("k1", "w")
    assert db.undo == [{"k1": "v"}]
    assert db.count("v") == 999 and db.count("w") == 1


def test_counts_index_has_no_zero_entries(m):
    db = m.Database()
    db.set("a", "x")
    db.set("a", "y")
    db.delete("a")
    assert dict(db.counts) == {} and db.data == {}


def random_script(rng, n):
    lines = []
    for _ in range(n):
        r = rng.random()
        k, v = rng.choice("abcd"), rng.choice("123")
        if r < 0.3:
            lines.append(f"SET {k} {v}")
        elif r < 0.4:
            lines.append(f"DELETE {k}")
        elif r < 0.55:
            lines.append(f"GET {k}")
        elif r < 0.65:
            lines.append(f"COUNT {v}")
        elif r < 0.8:
            lines.append("BEGIN")
        elif r < 0.9:
            lines.append("ROLLBACK")
        else:
            lines.append("COMMIT")
    return lines


@pytest.mark.parametrize("seed", range(10))
def test_random_scripts_match_snapshot_reference(m, seed):
    lines = random_script(random.Random(seed), 400)
    assert m.run(lines) == m.run(lines, m.SnapshotDB)


@pytest.mark.parametrize("seed", range(5))
def test_counts_index_consistent_after_random_script(m, seed):
    db = m.Database()
    for line in random_script(random.Random(100 + seed), 300):
        m.execute(db, line)
        expected = {}
        for v in db.data.values():
            expected[v] = expected.get(v, 0) + 1
        assert dict(db.counts) == expected
