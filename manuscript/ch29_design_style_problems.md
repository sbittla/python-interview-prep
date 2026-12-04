# Chapter 29. Design-Style Problems (Low-Level Design)

**Tier:** ★ Core · **Tracks:** S, M, L · **Study time:** 6–8 hours · **Prerequisites:** Chapters 6, 13, 15, 17, 24

"Design an LRU cache" is a coding question with a class-shaped answer: a small API, a
complexity target per operation, and data structures that meet it.

**Learning objectives**

- Turn a vague prompt into an API with a complexity target per operation.
- Pair a hash map with a linked list, array, heap, trie or sorted list to hit those targets.
- Make time-dependent designs testable by injecting the clock.
- State the error guarantees of Bloom filters, count-min sketches and HyperLogLog.

> **Recognise it**
>
> | You hear / see | Reach for |
> |---|---|
> | "evict least recently / frequently used", "O(1) get and put" | dict + doubly linked list; frequency buckets |
> | "O(1) insert, delete **and** random element" | list + value→index dict |
> | "at most N requests per T seconds", "in the last 5 minutes" | deque of timestamps, ring buckets, token bucket |
> | "value at time t", "as of" | per-key sorted versions + `bisect` |
> | "suggest completions as the user types" | trie with cached top-k |
> | "too many items to store exactly", "approximately" | Bloom filter, count-min sketch, HyperLogLog |
> | "add servers without reshuffling keys" | consistent hashing |

## 29.1 Approach for design-style coding rounds: API first, then data structures

Work in this order, out loud:

| Step | What you say or write |
|---|---|
| 1. Requirements (2–3 min) | Capacity, tie-breaking, what "missing" returns, threads? |
| 2. API | Class, method signatures, return values, errors |
| 3. Targets | Complexity per operation; which operation is hot |
| 4. Data structures | One per requirement, and how they stay in sync |
| 5. Code (15–20 min) | Private helpers first (`_unlink`, `_touch`, `_write`), then public methods |
| 6. Test, follow-ups | Walk a sequence; empty, capacity 1, update; then threads, TTL |

Two habits: route **every mutation through one helper** so the structures stay in sync,
and **never read the wall clock** (take timestamps or a `clock`). Test with operation
sequences and a seeded reference model (→ §31.2).

## 29.2 LRU cache: `OrderedDict` and hash map + doubly linked list

### Worked problem 1 — LRU cache (ex01)

**Requirements.** Fixed capacity; `get` and `put` both count as a use; when a new key
would exceed capacity, evict the least recently used key. `get` of a missing key returns
-1. **API:** `LRUCache(capacity)`, `get(key)`, `put(key, value)`. **Target:** O(1) average
for both.

| Rung | Data structure | get / put | Why move up |
|---|---|---|---|
| 1 | list of (key, value), LRU → MRU | O(n) / O(n) | every call scans |
| 2 | dict + "last used" tick | O(1) / O(n) when evicting | a full cache evicts on *every* new key |
| 3 | `OrderedDict`: `move_to_end`, `popitem(last=False)` | O(1) / O(1) | ship it; but "now without it" is common |
| 4 | dict key → node + doubly linked list | O(1) / O(1) | — |

The dict finds the node; the doubly linked list (→ §13.7) unlinks it in O(1) because the
node knows its neighbours. Sentinels remove every empty-list special case.

```python
class Node:
    __slots__ = ("key", "value", "prev", "next")
    def __init__(self, key=None, value=None):
        self.key, self.value, self.prev, self.next = key, value, None, None

class LRUCache:
    def __init__(self, capacity: int):
        self.capacity, self.map = capacity, {}          # key -> Node
        self.head, self.tail = Node(), Node()           # sentinels: LRU side, MRU side
        self.head.next, self.tail.prev = self.tail, self.head

    def _unlink(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def _append(self, node):                            # insert just before tail = MRU
        node.prev, node.next = self.tail.prev, self.tail
        self.tail.prev.next = node
        self.tail.prev = node

    def get(self, key):
        node = self.map.get(key)
        if node is None:
            return -1
        self._unlink(node)
        self._append(node)
        return node.value

    def put(self, key, value):
        if key in self.map:
            self._unlink(self.map.pop(key))
        node = self.map[key] = Node(key, value)
        self._append(node)
        if len(self.map) > self.capacity:
            lru = self.head.next
            self._unlink(lru)
            del self.map[lru.key]                       # why the node stores its key

c = LRUCache(2)
c.put(1, "a"); c.put(2, "b"); print(c.get(1))           # 1 is now MRU
c.put(3, "c"); print(c.get(2), c.get(3))                # 2 was evicted
c.put(1, "A"); c.put(4, "d"); print(c.get(3), c.get(1), sorted(c.map))
```

```text
a
-1 c
-1 A [1, 4]
```

**Complexity:** O(1) average per call; O(capacity) space. CPython's `functools.lru_cache`
uses the same design (dict + circular doubly linked list).
→ repo: `chapters/ch29_design_style_problems/solutions/ex01_lru_cache.py` (all four rungs)

**Edge cases:** capacity 1; `put` on an existing key (refresh, never evict); a `get` miss
must not reorder; falsy values (`0`, `None`).
**Wrong-but-tempting:** evicting *before* checking whether the key exists (a full cache
drops a key on a mere update); nodes without a `key` (eviction cannot clean the dict);
`list.remove` to reorder (O(n)).
**Follow-ups:** a lock per public method; per-entry TTL; capacity by total size.

## 29.3 LFU cache ◆

Evict the least *frequently* used key, ties to the least recent. A scan is O(n) per
evicting put; a lazy heap O(log H). O(1): `key → value`, `key → freq`, `freq →
OrderedDict` (each bucket an LRU list, → §6.7) and `min_freq`. A touch moves a key from
bucket f to f + 1; eviction pops the oldest key of bucket `min_freq`, which resets to 1
on insert and becomes f + 1 when bucket f = `min_freq` empties (the classic missed case).
Trace of ex02's `LFUCache(2)`:

| Operation | Buckets (freq → keys, oldest first) | `min_freq` |
|---|---|---|
| `put(1)`, `put(2)` | `{1: [1, 2]}` | 1 |
| `get(1)` | `{1: [2], 2: [1]}` | 1 |
| `put(3)`: evicts 2 | `{1: [3], 2: [1]}` | 1 |
| `get(3)`: bucket 1 empties | `{2: [1, 3]}` | 2 |

**Edge cases:** capacity 0 stores nothing; `put` on an existing key bumps its frequency; a
tie in the min bucket evicts the least recent (ex02).

## 29.4 Insert / delete / getRandom in O(1)

A set cannot be indexed (`random.choice` on a set raises `TypeError: 'set' object is not
subscriptable`); a list picks randomly in O(1) but removes in O(n). Combine a list with a
value → index dict, and delete by moving the last element into the hole.

```python
import random

class RandomizedSet:
    def __init__(self, seed=0):
        self.rng, self.items, self.pos = random.Random(seed), [], {}

    def insert(self, x):
        if x in self.pos:
            return False
        self.pos[x] = len(self.items)
        self.items.append(x)
        return True

    def remove(self, x):
        if x not in self.pos:
            return False
        i, last = self.pos[x], self.items[-1]
        self.items[i], self.pos[last] = last, i     # move last into the hole
        self.items.pop()
        del self.pos[x]                             # after pos[last]: x may BE last
        return True

    def get_random(self):
        return self.items[self.rng.randrange(len(self.items))]

s = RandomizedSet(seed=1)
print([s.insert(v) for v in (5, 6, 7, 5)], s.remove(5), s.remove(9), s.items, s.pos)
print(s.remove(6), s.items, s.pos)                  # removing the last element
```

```text
[True, True, True, False] True False [7, 6] {6: 1, 7: 0}
True [7] {7: 0}
```

All three are O(1) average. **Wrong-but-tempting:** `del pos[x]` *before* `pos[last] = i`
re-creates `x` when it was the last element. With duplicates, map each value to a *set*
of indices (ex03).

## 29.5 Rate limiter: fixed window, sliding log, token bucket

### Worked problem 2 — per-client rate limiter (ex04)

**Requirements.** `allow(client) -> bool`; at most `limit` requests per `window` seconds
per client; timestamps non-decreasing. **API:** `Limiter(limit, window, clock)`, where
`clock()` returns seconds; tests pass a fake clock and never sleep.

| Algorithm | State per client | Time | Why move on |
|---|---|---|---|
| Fixed window | (window index, count) | O(1) | admits 2 × limit across a boundary |
| Sliding log | deque of accepted timestamps | O(1) amortised | exact, but O(limit) memory per client |
| Sliding window counter | previous + current counts | O(1) | prev × overlap + curr assumes even spread |
| Token bucket | (tokens, last refill) | O(1) | — (bursts ≤ capacity, fixed long-run rate) |

```python
from collections import deque

class SlidingLogLimiter:
    def __init__(self, limit, window, clock):
        self.limit, self.window, self.clock, self.logs = limit, window, clock, {}

    def allow(self, client):
        now = self.clock()
        log = self.logs.setdefault(client, deque())
        while log and log[0] <= now - self.window:      # drop timestamps out of (now-w, now]
            log.popleft()
        if len(log) < self.limit:
            log.append(now)                             # log accepted requests only
            return True
        return False

class TokenBucketLimiter:
    def __init__(self, capacity, rate, clock):
        self.capacity, self.rate, self.clock, self.buckets = capacity, rate, clock, {}

    def allow(self, client):
        now = self.clock()
        tokens, last = self.buckets.get(client, (self.capacity, now))
        tokens = min(self.capacity, tokens + (now - last) * self.rate)  # lazy refill
        ok = tokens >= 1
        self.buckets[client] = (tokens - ok, now)       # True counts as 1
        return ok

now = 0.0
clock = lambda: now                                     # injected: tests move time by hand
log, bucket = SlidingLogLimiter(3, 10, clock), TokenBucketLimiter(3, 0.3, clock)
times, out = [9.5, 9.6, 9.7, 10.0, 10.1, 10.2, 19.6, 25.0], []
for now in times:
    out.append(f"{log.allow('u'):d}{bucket.allow('u'):d}")
print(times, "log:", "".join(o[0] for o in out), "bucket:", "".join(o[1] for o in out))
```

```text
[9.5, 9.6, 9.7, 10.0, 10.1, 10.2, 19.6, 25.0] log: 11100011 bucket: 11100011
```

On the same requests ex04's fixed window prints `11111101`, six admissions within 0.7 s,
because 10.0 starts a new window; the sliding counter prints `11101011`.
→ repo: `chapters/ch29_design_style_problems/solutions/ex04_rate_limiter.py`

**Edge cases:** limit 1; a request exactly at now − window is outside (the `<=` pop); a
burst at t = 0 on a full bucket admits exactly `capacity`; a long idle gap caps tokens at
`capacity`; clients never share state.

**Wrong-but-tempting:** logging *rejected* requests (a retrying client never gets back
in); `time.time()` inside `allow` (untestable); "fixed window is exact". **Follow-ups:**
`Retry-After` (oldest logged timestamp + window − now); evicting idle clients; a
distributed limiter, where check-and-update must be atomic in the shared store.

## 29.6 Hit counter

`get_hits(t)` counts hits in (t − 300, t]; timestamps arrive in order. A list rescans all
hits, O(n); a deque of timestamps is O(1) amortised but stores 3 × 10⁸ entries at 10⁶ hits/s.

| Rung | hit / get_hits | Memory | Note |
|---|---|---|---|
| ring of 300 (second, count) slots, slot = t % 300 | O(1) / O(300) | fixed | reset stale slots on hit |
| deque of (second, count) + running total | O(1) / O(1) amortised | ≤ 300 pairs | usually best |

**Wrong-but-tempting:** ring slots without their second: after a gap, old counts look
current (ex05).

## 29.7 Time-based key-value store

`get(key, ts)` returns the value with the largest timestamp ≤ ts. Timestamps increase per
key, so appends keep versions sorted and `get` is a binary search: O(log v).

```python
from bisect import bisect_right
from collections import defaultdict

class TimeMap:
    def __init__(self):
        self.times, self.values = defaultdict(list), defaultdict(list)

    def set(self, key, value, ts):                  # ts strictly increases per key
        self.times[key].append(ts)
        self.values[key].append(value)

    def get(self, key, ts):
        i = bisect_right(self.times.get(key, []), ts)   # versions with time <= ts
        return self.values[key][i - 1] if i else ""

tm = TimeMap()
tm.set("cfg", "v1", 10); tm.set("cfg", "v2", 20)
print([tm.get("cfg", t) for t in (5, 10, 15, 20, 99)], repr(tm.get("nope", 1)))
```

```text
['', 'v1', 'v1', 'v2', 'v2'] ''
```

**Wrong-but-tempting:** `bisect_left` (→ §6.9) returns the index *of* an exact match, so
`i - 1` skips it. Out-of-order writes need `insort` (O(v)) or a balanced tree (ex06).

## 29.8 In-memory key-value database with transactions ◆

Commands `SET`, `GET`, `DELETE`, `COUNT value` and nested `BEGIN`/`ROLLBACK`/`COMMIT`.
Copying the dict on `BEGIN` costs O(n) per level. Instead keep an **undo log** per open
transaction: before its *first* write to a key, record the old value (or `MISSING`).
A `value → count` index makes `COUNT` O(1).

| Command | Data | Undo stack |
|---|---|---|
| `SET a 10`, `SET b 10` | a=10, b=10 | `[]` (no transaction: nothing logged) |
| `BEGIN`, `SET a 20`, `DELETE b` | a=20 | `[{a: 10, b: 10}]` |
| `BEGIN`, `SET a 30` | a=30 | `[{a: 10, b: 10}, {a: 20}]` |
| `ROLLBACK` | a=20 | `[{a: 10, b: 10}]` (replayed `{a: 20}`) |
| `COMMIT` | a=20 | `[]` (outermost: log discarded) |

`ROLLBACK` replays the innermost log, O(keys changed), *without logging the replay*. A
nested `COMMIT` merges the child log into the parent with `setdefault` (the parent's older
value wins); one `_write` helper updates data, counts and log (ex07).

## 29.9 Task scheduler / job queue

**Cooldown scheduling** (equal labels at least n slots apart): with f the highest count
and k the number of labels having it, the minimum length is
`max(len(tasks), (f - 1) * (n + 1) + k)`: f − 1 frames of length n + 1, then a last
frame of k tasks; if other tasks overfill the gaps, nothing idles. "AAABBC", n = 2 gives
7 (`ABCAB_A`). Dropping the `max` is wrong: "AAABBBCCDDE", n = 2 needs 11, not 8.

**Job queue** (`schedule(name, run_at, priority, every)`, `cancel(id)`, `run_until(t)`):
a heap of `(run_at, priority, seq, id)`; `seq` breaks ties by submission order (→ §15.2).
Cancel is **lazy**: drop the id from a live dict in O(1); skip its heap entry when it
surfaces. Recurring jobs are re-pushed at `run_at + every` (ex08).

## 29.10 Autocomplete system (trie-based)

### Worked problem 3 — search-box autocomplete (ex09)

**Requirements.** Given sentences with counts, return up to k = 3 completions of a
prefix, higher count first, ties alphabetical; a submission adds 1. **Load:** keystrokes
read, submissions write. **API:**
`Autocomplete(sentences, counts, k)`, `suggest(prefix)`, `record(sentence)`.

| Rung | suggest | record | Why move up |
|---|---|---|---|
| scan, filter, sort | O(N·L + M log M) | O(1) | reads every sentence per keystroke |
| trie (→ §17.1), DFS the prefix's subtree | O(P + subtree) | O(L) | short prefixes have huge subtrees |
| trie with cached top-k per node | O(P + k) | O(L · k log k) | — |

The design decision: move work from the hot read path to the rare write path.

```python
class TrieNode:
    __slots__ = ("children", "top")
    def __init__(self):
        self.children, self.top = {}, []           # top: best k sentences below here

class Autocomplete:
    def __init__(self, sentences, counts, k=3):
        self.k, self.root, self.counts = k, TrieNode(), {}
        for s, c in zip(sentences, counts):
            self.counts[s] = self.counts.get(s, 0) + c
        for s in self.counts:
            self._refresh(s)

    def _refresh(self, s):                         # O(L * k log k): the write path
        node, rank = self.root, lambda x: (-self.counts[x], x)
        for ch in [""] + list(s):
            if ch:
                node = node.children.setdefault(ch, TrieNode())
            if s not in node.top:
                node.top.append(s)
            node.top.sort(key=rank)
            del node.top[self.k:]

    def record(self, s):                           # counts only grow -> caches stay valid
        self.counts[s] = self.counts.get(s, 0) + 1
        self._refresh(s)

    def suggest(self, prefix):                     # O(P + k): the read path
        node = self.root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return []
        return list(node.top)

ac = Autocomplete(["i love you", "island", "ironman", "i love coding", "iris"], [5, 3, 2, 2, 2])
print(ac.suggest("i"), ac.suggest("ir"), ac.suggest("x"))
for _ in range(3):
    ac.record("iris")
print(ac.suggest("i"))
```

```text
['i love you', 'island', 'i love coding'] ['iris', 'ironman'] []
['i love you', 'iris', 'island']
```

→ repo: `chapters/ch29_design_style_problems/solutions/ex09_autocomplete.py`

**Edge cases:** empty prefix (root's top k); fewer than k matches; a prefix that is itself
a sentence (`"island"`); equal counts ordered alphabetically; recording a brand-new
sentence creates its path.

Caches stay correct because a rising count changes only nodes on that sentence's path, where
it re-sorts inside the top k or displaces the k-th. **Wrong-but-tempting:** count
*decreases* with the same cache (an evicted sentence may belong back: subtree rescan);
`sorted(..., reverse=True)` on `(count, sentence)`, which also reverses the alphabetical
tie-break. **Follow-ups:** streaming `type(ch)` keeping the current node; recency decay;
sharding by first letter.

## 29.11 Probabilistic structures: Bloom filter, count-min sketch, HyperLogLog ◆

They trade exactness for memory fixed in advance (sized for the expected n or target
error), not growing with every item. Hash with
`hashlib`: built-in `hash` of `str` and `bytes` is randomised per process by default.

**Bloom filter** (ex10): m bits; `add` sets k hashed bits; a lookup answers "possibly
present" if all k are set, else "definitely absent". Assuming independent, uniformly
random positions, the false-positive rate after n inserts is approximately

  p ≈ (1 − e^(−kn/m))^k

which approximates (1 − (1 − 1/m)^(kn))^k. Both slightly *underestimate* the true rate,
negligibly for large m. It is minimised at k = (m/n) ln 2; for a target p that gives
m = −n ln p / (ln 2)² ≈ 9.6 bits per item at 1 %, and about 4.8 more bits per item for
each further factor of 10. For n = 1000, p = 1 %, ex10 sizes m = 9586, k = 7 and measures
0.0100 on 20,000 non-members (3000 items: 0.4288 vs 0.4360 predicted).
Double hashing (`h1 + i·h2 mod m`) derives k positions from one digest. Deletion needs a
counting Bloom filter.

| Sketch | Answers | Memory | Guarantee |
|---|---|---|---|
| Bloom filter | "seen x?" | m bits | one-sided: false positives only |
| Count-min sketch | "how often x?" | d rows × w counters | never undercounts (non-negative updates); with w = ⌈e/ε⌉, d = ⌈ln(1/δ)⌉, P(over by more than εN) ≤ δ, N = total count |
| HyperLogLog | "how many distinct?" | m = 2^b small registers | relative standard error ≈ 1.04/√m |

**Count-min:** add increments one counter per row; estimate = minimum over rows, since
collisions only add. **HyperLogLog:** b hash bits pick a register, which keeps the maximum
position of the first 1-bit in the remaining bits; a scaled harmonic mean of 2^register
estimates the cardinality (linear counting while registers are still 0). HLLs merge by
element-wise max (ex11).

## 29.12 Consistent hashing ◆

With `servers[h(key) % N]`, a key stays only if h mod N = h mod (N + 1), so about
N/(N + 1) of keys move when a server is added. Consistent hashing puts servers at points
on a ring of 2⁶⁴ positions; a key belongs to the first point clockwise (`bisect_right`,
wrapping to index 0). A new server takes keys only from its successors, about 1/(N + 1)
of them. One point per server leaves arcs uneven; **virtual nodes** (V points per server,
lookup O(log(NV))) even out the load. Output of `chapters/ch29_design_style_problems/solutions/ex12_consistent_hashing.py`
(10 → 11 servers, 20,000 keys):

```text
modulo, 10 -> 11 servers: moved 0.908
ring vnodes=1    moved 0.005  max/mean load 2.17
ring vnodes=10   moved 0.099  max/mean load 1.42
ring vnodes=100  moved 0.103  max/mean load 1.09
```

With one point, s10 landed on a tiny arc: averages hide variance. Replicas: the next R
*distinct* servers clockwise.

## 29.13 Practice set

Timed: ex01 (25 min), ex03 (20), ex06 (20), ex04 (40), ex09 (40); then ex05, ex08 and the
◆ set. Chapter 45 problems 133–138 add more.

## Interviewer's view

- **Rewarded:** ties and capacity clarified first; per-operation complexity up front;
  injected clocks and RNGs; a test walk with an update and an eviction.
- **Penalised:** coding before the API is agreed; O(n) hidden in a helper; "approximate"
  without saying which way it errs.

## Exercises

All in `chapters/ch29_design_style_problems/` (WP = worked problem).

| ID | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | LRU cache (WP 1) | ★ | dict + doubly linked list |
| ex02 | LFU cache | ◆ | frequency buckets |
| ex03 | Insert / delete / getRandom O(1) | ★ | list + index map |
| ex04 | Rate limiters (WP 2) | ★ | windows, token bucket |
| ex05 | Hit counter | ★ | deque, ring buckets |
| ex06 | Time-based KV store | ★ | `bisect` on versions |
| ex07 | KV database with transactions | ◆ | undo-log stack |
| ex08 | Task scheduler and job queue | ★ | heap + lazy cancel |
| ex09 | Autocomplete (WP 3) | ★ | trie + top-k cache |
| ex10 | Bloom filter | ◆ | bit array |
| ex11 | Count-min sketch, HyperLogLog | ◆ | hashed counters |
| ex12 | Consistent hashing | ◆ | sorted ring |

## Checkpoint quiz

1. Why must an LRU list node store its key?
2. In `RandomizedSet.remove`, why must `del pos[x]` come after `pos[last] = i`?
3. A fixed window allows 100 per minute. How many can it admit within two seconds?
4. A Bloom filter says "present". What do you know? And if it says "absent"?
5. Why does the job queue's heap tuple include a sequence number?

<details>
<summary>Answers</summary>

1. Eviction finds the head node and must delete its dict entry; that needs the key.
2. If `x` is last, `pos[last] = i` would re-insert `x` with a stale index.
3. 200: 100 at the end of one window, 100 at the start of the next.
4. "Present" = possibly present; "absent" is certain.
5. FIFO among equal (time, priority), and Python never compares the payloads.

</details>

## Summary card

- Method: requirements → API → per-operation targets → structures → helpers → test walk.
- LRU: dict + doubly linked list (or `OrderedDict`); LFU: `freq → OrderedDict` + `min_freq`.
- O(1) random: list + value→index dict, swap-with-last delete.
- Limiters: fixed window bursts at edges, sliding log exact, token bucket bursts + rate. Inject the clock.
- Time-based KV: `bisect_right`, take `i - 1`. Transactions: undo log per level.
- Scheduling: `max(len, (f-1)(n+1)+k)`; heap of `(time, prio, seq, id)` + lazy cancel.
- Autocomplete: per-node top-k cache; pay on writes, not keystrokes.
- Bloom p ≈ (1 − e^(−kn/m))^k, best k = (m/n) ln 2; count-min never undercounts; HLL ≈ 1.04/√m; ring moves ≈ 1/(N+1).
