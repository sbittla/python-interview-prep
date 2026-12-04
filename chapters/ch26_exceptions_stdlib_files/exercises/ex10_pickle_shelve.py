"""
Exercise 10 — pickle, its security hole, and shelve            [Tier: ○ Reference]
Chapter 26 · Pattern: serialisation trust boundaries · Target time: 20 min

Problem
-------
1. ``roundtrip(obj)`` pickles and unpickles ``obj`` and returns the copy.
2. ``Tracer`` is a class whose ``__reduce__`` tells pickle to call ``record_call("payload ran")``
   while *loading*. ``unsafe_load_runs_code()`` dumps a ``Tracer`` and loads it with plain
   ``pickle.loads``, returning the module-level ``CALLS`` list to prove that loading executed a
   function chosen by whoever produced the bytes. (The function is harmless — it only appends to
   a list — but an attacker would name ``os.system`` instead.)
3. ``RestrictedUnpickler`` allows only an explicit allow-list of globals; ``safe_loads(data)``
   uses it, so the ``Tracer`` payload raises ``pickle.UnpicklingError``.
4. ``shelve_demo(directory)`` stores two records in a ``shelve`` database inside ``directory``
   and returns the sorted keys and one value read back.

Examples
--------
>>> roundtrip({"a": [1, 2], "b": (3, 4)})
{'a': [1, 2], 'b': (3, 4)}

Constraints
-----------
- Never unpickle data from an untrusted source. The restricted unpickler reduces the risk; it is
  not a sandbox. Prefer JSON (or a schema'd format) across trust boundaries.
- Do not execute anything harmful — the demo only appends to a list.

Hints
-----
- ``__reduce__`` returns ``(callable, args)``; pickle stores the callable *by name*.
- ``pickle.Unpickler.find_class(module, name)`` is the hook to override.
- ``shelve.open(path)`` behaves like a dict whose values are pickled; use it as a context manager.

Follow-ups
----------
- Why can pickle not serialise a lambda or an open file?
- What does ``protocol=pickle.HIGHEST_PROTOCOL`` change?
"""
from __future__ import annotations

import builtins
import pickle
import shelve
import tempfile
from dataclasses import dataclass
from pathlib import Path

CALLS: list[str] = []


def record_call(message: str) -> str:  # provided
    """Harmless stand-in for an attacker's callable (e.g. os.system)."""
    CALLS.append(message)
    return message


@dataclass
class Point:
    x: int
    y: int


class Tracer:
    def __reduce__(self):
        # On load, pickle will call record_call("payload ran") — chosen by the *producer* of the bytes.
        raise NotImplementedError("TODO")


def roundtrip(obj):
    raise NotImplementedError("TODO")


def unsafe_load_runs_code() -> list[str]:
    raise NotImplementedError("TODO")


SAFE_BUILTINS = {"list", "dict", "set", "frozenset", "tuple", "str", "int", "float", "bool", "complex"}


class RestrictedUnpickler(pickle.Unpickler):
    def find_class(self, module: str, name: str):
        # Protocols 0-2 write the Python 2 name "__builtin__"; overriding find_class skips the
        # default fix_imports mapping, so accept both spellings.
        raise NotImplementedError("TODO")


def safe_loads(data: bytes):
    raise NotImplementedError("TODO")


def shelve_demo(directory: Path) -> tuple[list[str], dict]:
    raise NotImplementedError("TODO")


def main() -> None:
    print("== roundtrip ==")
    for obj in [{"a": [1, 2], "b": (3, 4)}, Point(1, 2), {1, 2, 3}]:
        copy = roundtrip(obj)
        print(f"{copy!r:<28} equal: {copy == obj}  same object: {copy is obj}")
    try:
        pickle.dumps(lambda x: x)
    except (pickle.PicklingError, AttributeError):
        print("lambda cannot be pickled: functions are stored by name")  # error type varies by version

    print("\n== loading a pickle can run code ==")
    for line in unsafe_load_runs_code():
        print("  ", line)

    print("\n== restricted unpickler ==")
    print("plain data ok:", safe_loads(pickle.dumps({"k": [1, 2.5, "x"]})))
    try:
        safe_loads(pickle.dumps(Tracer()))
    except pickle.UnpicklingError as exc:
        print("blocked:", exc)

    print("\n== shelve ==")
    with tempfile.TemporaryDirectory() as tmp:
        keys, grace = shelve_demo(Path(tmp))
        print("keys:", keys, "| grace:", grace)


if __name__ == "__main__":
    main()
