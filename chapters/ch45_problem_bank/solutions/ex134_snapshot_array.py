"""
Exercise 134 — Array With Cheap Snapshots                     [Tier: ◆ Extended]
Chapter 45 · Design-style problems · Intermediate · Pattern: Per-index version history + binary search · Target time: 20 min

Problem
-------
Design `SnapshotArray(length)`, an array of `length` zeros:
- `set(index, val)`: write val at index.
- `snap()`: take a snapshot and return its id (0, 1, 2, ...).
- `get(index, snap_id)`: return the value at index as it was when snapshot snap_id
  was taken.
`solve(ops, args)` replays an operation list (ops[0] is the constructor) and returns
each call's result (None for the constructor and `set`). (Resembles the well-known
"Snapshot Array" problem.)

Examples
--------
>>> solve(["SnapshotArray", "set", "snap", "set", "get", "snap", "get"],
...       [[3], [0, 5], [], [0, 6], [0, 0], [], [0, 1]])
[None, None, 0, None, 5, 1, 6]

Constraints
-----------
- 1 <= length <= 5 * 10^4; up to 5 * 10^4 calls in total.
- 0 <= snap_id < number of snaps taken so far.

Hidden edge cases
-----------------
- get for an index never set: 0.
- Several sets to the same index between two snaps: only the last one is visible.
- Many snaps with no sets in between: they must not cost O(length) each.
- get(index, s) where index was last written long before snapshot s.

Hints
-----
1. Copying the whole array on every snap is O(length) per snap: too slow and too big.
2. For each index keep a list of (snap_id, value) pairs in increasing snap_id.
3. A get is "the last pair with snap_id <= s": binary search.

Approach ladder
---------------
1. Brute force — snap copies the whole array. O(length) per snap and memory
   O(length * snaps); get is O(1).
2. Optimal — per-index history [(snap_id, value), ...]; set overwrites the last pair if
   it has the current snap_id, otherwise appends; get bisects. O(1) set and snap,
   O(log h) get, O(length + sets) memory. We move up because snapshots now cost
   nothing when little changes.

Complexity
----------
Optimal: set O(1), snap O(1), get O(log h) where h is that index's history length.

Follow-ups
----------
- Diff two snapshots (merge the histories of touched indices).
- Persistent arrays in general: path-copying segment trees give O(log n) everything.
- See also Chapter 29 ex06 (time-based key-value store), the same bisect-on-history idea.

Common wrong answers
--------------------
- Copying the array in snap (memory blow-up).
- Appending a new pair for every set in the same snap (still correct with bisect_right,
  but memory grows with sets, and bisect_left then returns a stale value).
- Searching for snap_id itself instead of "last entry <= snap_id".
"""
from __future__ import annotations

from bisect import bisect_right


def _replay(cls, ops: list[str], args: list[list]) -> list:
    """Construct with args[0], then call each later op; collect the return values."""
    obj = cls(*args[0])
    out: list = [None]
    for op, a in zip(ops[1:], args[1:]):
        out.append(getattr(obj, op)(*a))
    return out


class CopyingSnapshotArray:
    """Brute force: every snap stores a full copy."""

    def __init__(self, length: int) -> None:
        self.cur = [0] * length
        self.snaps: list[list[int]] = []

    def set(self, index: int, val: int) -> None:
        self.cur[index] = val

    def snap(self) -> int:
        self.snaps.append(self.cur[:])
        return len(self.snaps) - 1

    def get(self, index: int, snap_id: int) -> int:
        return self.snaps[snap_id][index]


class SnapshotArray:
    """history[i] = sorted list of [snap_id, value]; only changed indices grow."""

    def __init__(self, length: int) -> None:
        self.history = [[[-1, 0]] for _ in range(length)]
        self.snap_id = 0

    def set(self, index: int, val: int) -> None:
        h = self.history[index]
        if h[-1][0] == self.snap_id:
            h[-1][1] = val                    # same snapshot epoch: overwrite
        else:
            h.append([self.snap_id, val])

    def snap(self) -> int:
        self.snap_id += 1
        return self.snap_id - 1

    def get(self, index: int, snap_id: int) -> int:
        h = self.history[index]
        pos = bisect_right(h, snap_id, key=lambda pair: pair[0]) - 1   # key= needs 3.10+
        return h[pos][1]


def brute_force(ops: list[str], args: list[list]) -> list:
    return _replay(CopyingSnapshotArray, ops, args)


def solve(ops: list[str], args: list[list]) -> list:
    return _replay(SnapshotArray, ops, args)


# Minimal interview version
def minimal(ops, args):
    class Snap:
        def __init__(self, n):
            self.h, self.sid = [[[-1, 0]] for _ in range(n)], 0

        def set(self, i, v):
            h = self.h[i]
            if h[-1][0] == self.sid:
                h[-1][1] = v
            else:
                h.append([self.sid, v])

        def snap(self):
            self.sid += 1
            return self.sid - 1

        def get(self, i, s):
            h = self.h[i]
            return h[bisect_right(h, [s, float("inf")]) - 1][1]

    return _replay(Snap, ops, args)


def main() -> None:
    ops = ["SnapshotArray", "set", "snap", "set", "get", "snap", "get"]
    args = [[3], [0, 5], [], [0, 6], [0, 0], [], [0, 1]]
    print(f"example -> {solve(ops, args)}")
    ops2 = ["SnapshotArray", "snap", "snap", "set", "set", "snap", "get", "get", "get", "get"]
    args2 = [[2], [], [], [1, 4], [1, 9], [], [1, 0], [1, 2], [0, 2], [1, 1]]
    print(f"unset index, repeated sets -> {solve(ops2, args2)}")
    print(f"copying version agrees: {brute_force(ops2, args2) == solve(ops2, args2)}")
    print(f"minimal version: {minimal(ops2, args2)}")
    big = SnapshotArray(50_000)
    for _ in range(50_000):
        big.snap()                       # ids 0..49999, no copying
    big.set(7, 1)
    last = big.snap()                    # id 50000 sees the write
    print(f"50000 cheap snaps: get(7, 49999)={big.get(7, 49_999)} get(7, {last})={big.get(7, last)}")

if __name__ == "__main__":
    main()
