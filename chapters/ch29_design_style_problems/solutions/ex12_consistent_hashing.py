"""
Exercise 12 — Consistent Hashing with Virtual Nodes [Tier: ◆ Extended]
Chapter 29 · Pattern: sorted ring + binary search · Target time: 30 min

Problem
-------
Route keys to cache servers so that adding or removing a server moves as few keys as
possible.

    ring = HashRing(nodes, vnodes=100)
    ring.get_node(key)   -> the server that owns key
    ring.add_node(name)  -> None
    ring.remove_node(name) -> None  (KeyError if unknown)

Each server is hashed to `vnodes` points on a ring of 2**64 positions; a key belongs to
the first point clockwise from the key's hash (wrapping past the top back to 0). Use
`hashlib` so placement is the same in every process.

Examples
--------
>>> ring = HashRing(["a", "b", "c"], vnodes=50)
>>> ring.get_node("user:42") in {"a", "b", "c"}
True
>>> HashRing([], vnodes=1).get_node("x")
Traceback (most recent call last):
...
LookupError: ring is empty

Constraints
-----------
- Up to 10**3 servers, 1 <= vnodes <= 10**3, 10**6 lookups.

Approach ladder
---------------
1. Modulo hashing — `servers[h(key) % N]`. O(1) lookup, but going from N to N + 1
   servers keeps a key in place only when h % N == h % (N + 1): about N / (N + 1) of
   all keys move. Why move up: adding one cache server empties nearly the whole cache.
2. Ring, one point per server — sorted list of points, lookup = `bisect` O(log N).
   Adding a server takes keys only from its clockwise neighbour: about 1 / (N + 1) of
   the keys move. Why move up: with N random points the arcs are very uneven, so one
   server can own several times its fair share.
3. Ring with V virtual nodes per server — O(log(N * V)) lookup, O(N * V) memory.
   With a Python list, add_node does V `insort`s, each O(N * V) element shifts, and
   remove_node filters the list in O(N * V); a balanced tree / sorted container would
   make each point O(log(N * V)). Loads even out
   as V grows (spread shrinks roughly like 1 / sqrt(V)), still about 1 / (N + 1) moved.
   Weighted servers simply get more virtual nodes.

Hints
-----
- Keep two parallel sorted lists, `points` and `owners`, and use
  `i = bisect_right(points, h) % len(points)`.
- Virtual node labels like f"{name}#{i}" give each server V distinct hashes.

Follow-ups
----------
- Replication: walk clockwise and take the next R DISTINCT servers.
- Rendezvous (highest-random-weight) hashing: score every server per key, pick the
  max. O(N) lookup, no ring, same minimal-movement property.
- Hot keys still overload one server: consistent hashing balances keys, not traffic.
"""
from __future__ import annotations

import hashlib
from bisect import bisect_right, insort
from collections import Counter


# provided
def _h64(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:8], "big")


class ModuloRouter:
    """Rung 1: h(key) % N."""

    def __init__(self, nodes: list[str]) -> None:
        self.nodes = list(nodes)

    def get_node(self, key: str) -> str:
        if not self.nodes:
            raise LookupError("no servers")
        return self.nodes[_h64(key) % len(self.nodes)]

    def add_node(self, name: str) -> None:
        self.nodes.append(name)


class HashRing:
    """Rungs 2 and 3: vnodes=1 is the plain ring."""

    def __init__(self, nodes: list[str], vnodes: int = 100) -> None:
        if vnodes < 1:
            raise ValueError("vnodes must be >= 1")
        self.vnodes = vnodes
        self.ring: list[tuple[int, str]] = []      # sorted (point, owner)
        self.nodes: set[str] = set()
        for name in nodes:
            self.add_node(name)

    def add_node(self, name: str) -> None:
        if name in self.nodes:
            return
        self.nodes.add(name)
        for i in range(self.vnodes):
            insort(self.ring, (_h64(f"{name}#{i}"), name))

    def remove_node(self, name: str) -> None:
        if name not in self.nodes:
            raise KeyError(name)
        self.nodes.remove(name)
        self.ring = [entry for entry in self.ring if entry[1] != name]

    def get_node(self, key: str) -> str:
        if not self.ring:
            raise LookupError("ring is empty")
        i = bisect_right(self.ring, (_h64(key), "￿")) % len(self.ring)
        return self.ring[i][1]


# provided
def moved_fraction(before, after, keys: list[str]) -> float:
    return sum(before.get_node(k) != after.get_node(k) for k in keys) / len(keys)


# provided
def load_spread(router, keys: list[str]) -> float:
    """max load / mean load (1.0 = perfectly even)."""
    loads = Counter(router.get_node(k) for k in keys)
    return max(loads.values()) / (len(keys) / len(router.nodes))


def main() -> None:
    keys = [f"key-{i}" for i in range(20_000)]
    servers = [f"s{i}" for i in range(10)]

    old_mod, new_mod = ModuloRouter(servers), ModuloRouter(servers)
    new_mod.add_node("s10")
    print(f"modulo, 10 -> 11 servers: moved {moved_fraction(old_mod, new_mod, keys):.3f}")

    for v in (1, 10, 100, 500):
        old, new = HashRing(servers, v), HashRing(servers, v)
        new.add_node("s10")
        print(f"ring vnodes={v:<4} moved {moved_fraction(old, new, keys):.3f}"
              f"  max/mean load {load_spread(old, keys):.2f}")

    ring = HashRing(servers, 100)
    before = {k: ring.get_node(k) for k in keys}
    ring.remove_node("s3")
    changed = {before[k] for k in keys if ring.get_node(k) != before[k]}
    print("removing s3 only moves keys that s3 owned:", changed == {"s3"})
    try:
        HashRing([], 1).get_node("x")
    except LookupError as exc:
        print("empty ring ->", exc)


if __name__ == "__main__":
    main()
