# Chapter 29 — Design-Style Problems (Low-Level Design)

Manuscript: `manuscript/ch29_design_style_problems.md`. Standard library only.

| ID | Title | Tier | Pattern | Sections |
|---|---|---|---|---|
| ex01 | LRU cache: list → ticks → `OrderedDict` → dict + doubly linked list | ★ Core | hash map + doubly linked list | 29.1, 29.2 |
| ex02 | LFU cache: scan → lazy heap → frequency buckets | ◆ Extended | `freq -> OrderedDict` buckets + `min_freq` | 29.3 |
| ex03 | Insert / delete / getRandom in O(1) (+ multiset) | ★ Core | array + index map, swap-with-last | 29.4 |
| ex04 | Rate limiters with an injected clock | ★ Core | fixed window, sliding log, sliding counter, token bucket | 29.5 |
| ex05 | Hit counter | ★ Core | deque, ring buckets, compressed deque | 29.6 |
| ex06 | Time-based key-value store | ★ Core | per-key sorted versions + `bisect` | 29.7 |
| ex07 | In-memory KV database with nested transactions | ◆ Extended | undo-log stack, value-count index, command interpreter | 29.8 |
| ex08 | Task scheduler (cooldown) and job queue | ★ Core | counting formula; heap + lazy cancellation | 29.9 |
| ex09 | Autocomplete system | ★ Core | trie with per-node top-k cache | 29.10 |
| ex10 | Bloom filter | ◆ Extended | bit array + k hashes (double hashing) | 29.11 |
| ex11 | Count-min sketch and HyperLogLog | ◆ Extended | hashed counter arrays, register max-rank | 29.11 |
| ex12 | Consistent hashing with virtual nodes | ◆ Extended | sorted ring + `bisect` | 29.12 |

Section 29.13 (practice set) is this table: do ex01, ex03, ex04, ex06 and ex09 timed first.

## How to run

```bash
.venv/Scripts/python chapters/ch29_design_style_problems/solutions/ex01_lru_cache.py
.venv/Scripts/python -m pytest chapters/ch29_design_style_problems           # reference solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch29_design_style_problems  # your stubs
.venv/Scripts/python tools/run_all.py --chapter 29                          # regenerate outputs/
```

Each solution docstring holds the full statement, the approach ladder (every rung's
complexity and the reason to move up), hints and follow-ups; every rung is implemented as
its own class or function. `exercises/` holds the same file with the ladder removed and
bodies replaced by `raise NotImplementedError("TODO")`. Items marked `# provided`
(`FakeClock`, `_Node`, `TrieNode`, hash helpers, demo helpers) are given scaffolding.

Testing conventions used here:

- **Operation-sequence tests** replay a fixed script of calls and check every return value.
- **Seeded random tests** run hundreds of random operations against a tiny reference model
  (a list-based LRU, a `Counter`, a snapshot-copy database, a brute-force scan) and
  compare after every step.
- **Time never comes from the wall clock.** Rate limiters take a `clock` callable
  (`FakeClock` in tests, which also patch `time.time` to fail); hit counter, time map and
  job queue take timestamps as arguments.
