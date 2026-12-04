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
        raise NotImplementedError("TODO")

    @classmethod
    def for_error(cls, eps: float, delta: float) -> "CountMinSketch":
        raise NotImplementedError("TODO")

    def _cols(self, item: str):
        raise NotImplementedError("TODO")

    def add(self, item: str, count: int = 1) -> None:
        raise NotImplementedError("TODO")

    def estimate(self, item: str) -> int:
        raise NotImplementedError("TODO")


class HyperLogLog:
    def __init__(self, b: int = 10) -> None:
        raise NotImplementedError("TODO")

    def add(self, item: str) -> None:
        raise NotImplementedError("TODO")

    def count(self) -> float:
        raise NotImplementedError("TODO")

    def merge(self, other: "HyperLogLog") -> "HyperLogLog":
        raise NotImplementedError("TODO")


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
