"""
Exercise 07 — In-Memory KV Database with Nested Transactions [Tier: ◆ Extended]
Chapter 29 · Pattern: undo log stack + command interpreter · Target time: 45 min

Problem
-------
Build a tiny key-value database and a command interpreter for it.

    SET <key> <value>   store value
    GET <key>           print the value, or NULL
    DELETE <key>        remove the key (no-op if absent)
    COUNT <value>       print how many keys currently hold exactly this value
    BEGIN               open a (possibly nested) transaction
    ROLLBACK            undo every change made in the innermost open transaction;
                        print NO TRANSACTION if none is open
    COMMIT              fold the innermost transaction into its parent (or make it
                        permanent if it is the outermost); print NO TRANSACTION if none
    END                 stop processing

`run(commands) -> list[str]` executes the lines and returns everything that would be
printed. GET and COUNT must be O(1); BEGIN must be O(1) — no copying the whole database.

Examples
--------
>>> run(["SET a 10", "BEGIN", "SET a 20", "GET a", "ROLLBACK", "GET a", "END"])
['20', '10']

Constraints
-----------
- Up to 10**5 commands; nesting depth up to 10**3; keys and values have no spaces.

Hints
-----
- Funnel every mutation through one private `_write(key, value_or_MISSING)` that
  updates data, value counts and the undo log. Then SET, DELETE and ROLLBACK are trivial.
- ROLLBACK must not record into the undo log it is replaying.

Follow-ups
----------
- Make COMMIT close *all* transactions (a common variant) — a one-line change.
- Persistence: append each committed change to a write-ahead log and replay on start.
- Isolation between two concurrent clients (MVCC, see the time-based KV store).
"""
from __future__ import annotations

from collections import Counter

MISSING = object()          # sentinel: "key did not exist"


class SnapshotDB:
    """Rung 1: copy-on-BEGIN. Simple and correct, but O(n) per BEGIN and per COUNT."""

    def __init__(self) -> None:
        raise NotImplementedError("TODO")

    def set(self, key: str, value: str) -> None:
        raise NotImplementedError("TODO")

    def get(self, key: str) -> str | None:
        raise NotImplementedError("TODO")

    def delete(self, key: str) -> None:
        raise NotImplementedError("TODO")

    def count(self, value: str) -> int:
        raise NotImplementedError("TODO")

    def begin(self) -> None:
        raise NotImplementedError("TODO")

    def rollback(self) -> bool:
        raise NotImplementedError("TODO")

    def commit(self) -> bool:
        raise NotImplementedError("TODO")


class Database:
    """Rung 2: undo logs. All operations O(1) except ROLLBACK/COMMIT = O(keys touched)."""

    def __init__(self) -> None:
        raise NotImplementedError("TODO")

    def _write(self, key: str, value: object, log: bool = True) -> None:
        raise NotImplementedError("TODO")

    def set(self, key: str, value: str) -> None:
        raise NotImplementedError("TODO")

    def get(self, key: str) -> str | None:
        raise NotImplementedError("TODO")

    def delete(self, key: str) -> None:
        raise NotImplementedError("TODO")

    def count(self, value: str) -> int:
        raise NotImplementedError("TODO")

    def begin(self) -> None:
        raise NotImplementedError("TODO")

    def rollback(self) -> bool:
        raise NotImplementedError("TODO")

    def commit(self) -> bool:
        raise NotImplementedError("TODO")


# provided
class Stop(Exception):
    """Raised by `execute` on END."""


def execute(db, line: str) -> str | None:
    """Run one command line against db; return the text it prints (or None)."""
    raise NotImplementedError("TODO")


# provided
def run(commands: list[str], db_factory=Database) -> list[str]:
    db = db_factory()
    out: list[str] = []
    for line in commands:
        try:
            result = execute(db, line)
        except Stop:
            break
        if result is not None:
            out.append(result)
    return out


SCRIPT = """\
SET a 10
SET b 10
COUNT 10
BEGIN
SET a 20
DELETE b
COUNT 10
BEGIN
SET a 30
GET a
ROLLBACK
GET a
GET b
COMMIT
ROLLBACK
GET a
COUNT 20
BEGIN
SET c 5
BEGIN
SET c 6
COMMIT
ROLLBACK
GET c
FROB x
END
GET a"""


def main() -> None:
    lines = SCRIPT.splitlines()
    db = Database()
    width = max(len(line) for line in lines)
    print(f"{'command':<{width}}  | output         | open txns | data")
    for line in lines:
        try:
            result = execute(db, line)
        except Stop:
            print(f"{line:<{width}}  | (stop)")
            break
        print(f"{line:<{width}}  | {result or '':<14} | {len(db.undo):^9} | {dict(sorted(db.data.items()))}")
    print("snapshot DB gives the same outputs:", run(lines) == run(lines, SnapshotDB))
    print("COUNT index after script:", dict(sorted(db.counts.items())))


if __name__ == "__main__":
    main()
