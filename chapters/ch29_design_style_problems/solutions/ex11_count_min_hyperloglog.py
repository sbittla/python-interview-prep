"""
Exercise 11 — Count-Min Sketch and HyperLogLog      [Tier: ◆ Extended]
Chapter 29 · Pattern: probabilistic sketches (hash into small counter arrays) · Target time: 40 min

Problem
-------
A stream is too large to keep a counter per distinct item. Build two fixed-memory sketches.

1. `CountMinSketch(width, depth)` — approximate frequencies.
       cms.add(item, count=1) -> None
       cms.estimate(item)     -> int, never below the true count
       CountMinSketch.for_error(eps, delta) -> sketch whose estimate exceeds the true
           count by more than eps * N (N = total of all counts) with probability <= delta
2. `HyperLogLog(b)` — approximate number of DISTINCT items using m = 2**b registers.
       hll.add(item) -> None
       hll.count()   -> float estimate of the number of distinct items added
       hll.merge(other) -> new sketch for the union (same b)

Use `hashlib` (deterministic across processes), never the built-in `hash`.

Examples
--------
>>> cms = CountMinSketch.for_error(0.01, 0.01)
>>> cms.width, cms.depth
(272, 5)
>>> cms.add("a", 3); cms.estimate("a") >= 3
True
>>> hll = HyperLogLog(10)
>>> for i in range(5): hll.add(str(i))
>>> round(hll.count())
5

Constraints
-----------
- Items are strings. width, depth >= 1; 4 <= b <= 16.

Approach ladder
---------------
Frequencies
1. Exact `Counter` — exact, O(1) per update, O(distinct items) memory.
   Why move up: 10**9 distinct keys do not fit; heavy-hitter questions tolerate error.
2. Count-min sketch — `depth` rows of `width` counters, one hash per row. add increments
   one counter per row; estimate = min over the rows. O(depth) per operation,
   O(width * depth) memory, independent of the number of distinct items. Collisions only
   ADD to a counter, so the estimate never undercounts; with width = ceil(e / eps) and
   depth = ceil(ln(1 / delta)), P(estimate > true + eps * N) <= delta.
Distinct count
1. Exact `set` — O(distinct items) memory. Why move up: same reason.
2. HyperLogLog — the first b bits of a 64-bit hash pick a register; the register keeps
   the maximum "rank" (position of the first 1-bit) of the remaining 64 - b bits.
   O(1) per add, O(m) count, m small registers of memory. Relative standard error is
   about 1.04 / sqrt(m) (b = 10 -> m = 1024 -> about 3 %). For small cardinalities, when
   some registers are still 0, switch to linear counting m * ln(m / zeros).

Hints
-----
- `for_error`: width = ceil(e / eps), depth = ceil(ln(1 / delta)).
- One SHA-256 digest per (row, item) is simple; prefix the row number as a salt.
- HLL rank: `rank = (64 - b) - w.bit_length() + 1` where w is the low 64 - b bits
  (w == 0 gives 64 - b + 1).
- HLL estimate: alpha_m * m**2 / sum(2**-M[j]) with alpha_m = 0.7213 / (1 + 1.079 / m)
  (valid for m >= 128; the original paper lists constants for m = 16, 32, 64).

Follow-ups
----------
- Top-k heavy hitters: count-min sketch + a size-k min-heap of current estimates.
- Merging: count-min sketches with the same width/depth/hashes add element-wise;
  HLLs take the element-wise max — so per-shard sketches combine cheaply.
- Conservative update (only raise the counters that equal the current minimum) reduces
  count-min overestimation.
"""
from __future__ import annotations

import hashlib
import math
import random
from collections import Counter


# provided
def _h64(data: str) -> int:
    return int.from_bytes(hashlib.sha256(data.encode("utf-8")).digest()[:8], "big")


class CountMinSketch:
    def __init__(self, width: int, depth: int) -> None:
        if width <= 0 or depth <= 0:
            raise ValueError("width and depth must be positive")
        self.width, self.depth = width, depth
        self.rows = [[0] * width for _ in range(depth)]
        self.total = 0

    @classmethod
    def for_error(cls, eps: float, delta: float) -> "CountMinSketch":
        return cls(math.ceil(math.e / eps), math.ceil(math.log(1 / delta)))

    def _cols(self, item: str):
        for r in range(self.depth):
            yield r, _h64(f"{r}:{item}") % self.width

    def add(self, item: str, count: int = 1) -> None:
        if count < 0:
            raise ValueError("count-min sketch needs non-negative updates")
        for r, c in self._cols(item):
            self.rows[r][c] += count
        self.total += count

    def estimate(self, item: str) -> int:
        return min(self.rows[r][c] for r, c in self._cols(item))


class HyperLogLog:
    def __init__(self, b: int = 10) -> None:
        if not 4 <= b <= 16:
            raise ValueError("b must be in [4, 16]")
        self.b, self.m = b, 1 << b
        self.registers = [0] * self.m

    def add(self, item: str) -> None:
        x = _h64(item)
        j = x >> (64 - self.b)                       # first b bits choose the register
        w = x & ((1 << (64 - self.b)) - 1)           # remaining 64 - b bits
        rank = (64 - self.b) - w.bit_length() + 1    # position of the first 1-bit
        if rank > self.registers[j]:
            self.registers[j] = rank

    def count(self) -> float:
        m = self.m
        alpha = {16: 0.673, 32: 0.697, 64: 0.709}.get(m, 0.7213 / (1 + 1.079 / m))
        raw = alpha * m * m / sum(2.0 ** -r for r in self.registers)
        zeros = self.registers.count(0)
        if raw <= 2.5 * m and zeros:                 # small range: linear counting
            return m * math.log(m / zeros)
        return raw

    def merge(self, other: "HyperLogLog") -> "HyperLogLog":
        if other.b != self.b:
            raise ValueError("can only merge sketches with the same b")
        out = HyperLogLog(self.b)
        out.registers = [max(a, c) for a, c in zip(self.registers, other.registers)]
        return out


def main() -> None:
    rng = random.Random(29)
    # Zipf-like stream: item i appears roughly in proportion to 1 / (i + 1).
    weights = [1 / (i + 1) for i in range(5000)]
    stream = [f"item-{i}" for i in rng.choices(range(5000), weights=weights, k=100_000)]
    exact = Counter(stream)
    cms = CountMinSketch.for_error(eps=0.001, delta=0.01)
    for item in stream:
        cms.add(item)
    print(f"count-min: width={cms.width} depth={cms.depth} counters={cms.width * cms.depth}"
          f" for {len(exact)} distinct items, N={cms.total}")
    for item in ("item-0", "item-1", "item-9", "item-999"):
        print(f"  {item:<9} true={exact[item]:<6} estimate={cms.estimate(item)}")
    errors = [cms.estimate(k) - v for k, v in exact.items()]
    print("  never undercounts:", min(errors) >= 0,
          f"| share with error > eps*N ({0.001 * cms.total:.0f}):",
          f"{sum(e > 0.001 * cms.total for e in errors) / len(errors):.4f}")

    print("\nHyperLogLog, b=10 (m=1024 registers, expected error ~3.3%):")
    for n in (10, 1_000, 100_000):
        hll = HyperLogLog(10)
        for i in range(n):
            hll.add(f"user-{i}")
        est = hll.count()
        print(f"  true={n:<7} estimate={est:>10.1f}  error={abs(est - n) / n:.2%}")
    a, b = HyperLogLog(10), HyperLogLog(10)
    for i in range(6000):
        a.add(f"u{i}")
    for i in range(4000, 10_000):
        b.add(f"u{i}")
    both = HyperLogLog(10)
    for i in range(10_000):
        both.add(f"u{i}")
    union = a.merge(b)
    print(f"  union of [0, 6000) and [4000, 10000): estimate={union.count():.1f} (true 10000)")
    print("  merged registers == sketch of the whole stream:", union.registers == both.registers)


if __name__ == "__main__":
    main()
