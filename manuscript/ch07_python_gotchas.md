# Chapter 7. Python Gotchas and Interview Traps

**Tier:** ★ Core · **Tracks:** S, M, L · **Study time:** 5 hours · **Prerequisites:** Chapters 5–6

Canonical home for Python's traps. **Each listing is a predict-the-output quiz:** cover the
`text` block (real CPython 3.13 output), predict, then check. Version changes are in bold.

**Learning objectives**

- Explain each trap by its mechanism ("the default is evaluated once") and fix the cause.
- Spot the hidden O(n) in `pop(0)`, `x in list`, slicing and string `+=`.
- Prove each fix on an edge case.

> **Recognise it**
>
> State leaks between calls or instances → 7.1, 7.4. Changing the copy
> changed the original → 7.2, 7.3. Every callback sees the last loop value → 7.5. Equal objects,
> but `set`/`dict` fails → 7.7. Off by a cent, a half, or one on negatives → 7.8, 7.9. Second pass
> over data is empty → 7.12. Correct but times out at n = 10⁵ → 7.15–7.18.

## 7.1 References: mutable default arguments

```python
def add_tag(tag, tags=[]):           # wrong-but-tempting
    tags.append(tag)
    return tags

print(add_tag("python"), add_tag("sql"), add_tag.__defaults__)

def add_tag_fixed(tag, tags=None):
    if tags is None:
        tags = []
    tags.append(tag)
    return tags

print(add_tag_fixed("python"), add_tag_fixed("sql"))
```

```text
['python', 'sql'] ['python', 'sql'] (['python', 'sql'],)
['python'] ['sql']
```

A default is evaluated **once**, when `def` runs, and stored in `__defaults__`; both calls return
that one list. Default to `None` (or a private `_MISSING = object()` when `None` is legal).
Immutable defaults (`()`, `0`) are safe (ex01).

## 7.2 References: aliasing (`a = b = []`), shallow vs deep copy

```python
import copy

a = b = []
a.append(1)
x = y = [1]
x += [2]          # list += mutates in place: y sees it
x = x + [3]       # + builds a new list and rebinds x only
print(b, y, x)

cfg = {"db": {"port": 5432}, "tags": ["dev"]}
shallow, deep = cfg.copy(), copy.deepcopy(cfg)
shallow["db"]["port"] = 6543     # inner dict shared with cfg
deep["tags"].append("prod")      # independent
print(cfg, shallow["db"] is cfg["db"])
```

```text
[1] [1, 2] [1, 2, 3]
{'db': {'port': 6543}, 'tags': ['dev']} True
```

Assignment never copies. `a[:]`, `list(a)`, `.copy()`, `dict(d)` and `copy.copy` build a new
outer object but **share** the inner ones (shallow); `copy.deepcopy` copies recursively (a memo
handles cycles) in O(total size). A list inside a tuple is still mutable. Cheaper than a deep copy:
copy just the changed path, `{**cfg, "db": {**cfg["db"], "port": 1}}` (ex02).

## 7.3 References: `[[0] * n] * m` shares rows

```python
grid = [[0] * 3] * 2                 # two references to ONE row
grid[0][0] = 9
fixed = [[0] * 3 for _ in range(2)]
fixed[0][0] = 9
print(grid, fixed)
```

```text
[[9, 0, 0], [9, 0, 0]] [[9, 0, 0], [0, 0, 0]]
```

`*` repeats references. The inner `[0] * 3` is safe (assigning a cell rebinds a slot); a mutable
element (a row, a `[]` cell) must be created per position (ex03).

## 7.4 References: mutable class variables shared across instances

```python
class Cart:
    items = []                     # ONE list, on the class
    def add(self, item):
        self.items.append(item)    # read falls back to the class

a, b = Cart(), Cart()
a.add("apple")
print(b.items, "items" in vars(a))
```

```text
['apple'] False
```

Attribute *reads* fall back to the class; *assignment* creates an instance attribute, so
`self.n += 1` on a class-level int quietly stops sharing. Create mutable state in `__init__`;
`@dataclass` raises `ValueError` on `items: list = []` and asks for `field(default_factory=list)` (ex04, → §24.2, §24.8).

## 7.5 Scope: late binding in closures and loop lambdas; `nonlocal`

```python
fs = [lambda x: x * i for i in range(3)]
fixed = [lambda x, i=i: x * i for i in range(3)]   # bind the value now
print([f(10) for f in fs], [f(10) for f in fixed])

def make_counter():
    count = 0
    def step():
        nonlocal count      # without it: UnboundLocalError
        count += 1
        return count
    return step

c = make_counter()
print(c(), c(), c())
```

```text
[20, 20, 20] [0, 10, 20]
1 2 3
```

A closure captures the **variable** and reads it when called, after the loop ended; bind early
with a default argument or `functools.partial`. Assigning a name in a function makes it local for
the whole body; `nonlocal` rebinds the enclosing function's variable (ex05, → Ch. 25).

## 7.6 Equality: `is` vs `==`, small-integer caching, `bool` subclasses `int`

```python
print([1] == [1], [1] is [1])
x, y, p, q = int("256"), int("256"), int("257"), int("257")
print(x is y, p is q)
print(True + True, isinstance(True, int), {1: "int", True: "bool", 1.0: "float"})
```

```text
True False
True False
2 True {1: 'float'}
```

`==` compares values; `is` compares identity — use it only for `None` and sentinels. CPython
caches −5…256, an **implementation detail**; equal constants in one code object may also be
merged, so `257 is 257` can be `True` (→ §27.1). Since **3.8**, `is` with a literal raises a
`SyntaxWarning`. `True`, `1` and `1.0` are equal with equal hashes: one dict key, first key
object kept, last value wins.

## 7.7 Equality: `__eq__` without `__hash__`

```python
from dataclasses import dataclass

class P:
    def __init__(self, x): self.x = x
    def __eq__(self, o): return isinstance(o, P) and self.x == o.x

try:
    {P(1)}
except TypeError as e:
    print(P.__hash__, "TypeError:", e)

@dataclass(unsafe_hash=True)     # hashes a mutable field
class M:
    x: int

m = M(1)
s = {m}
m.x = 2
print(m in s, M(1) in s)
```

```text
None TypeError: unhashable type: 'P'
False False
```

Defining `__eq__` sets `__hash__ = None`: the identity hash would break the contract
**`a == b` ⇒ `hash(a) == hash(b)`** (collisions are fine). Hash only the immutable fields
`__eq__` compares: after `m.x = 2` the key sits under its old hash, equal to nothing there —
lost. `@dataclass(frozen=True)` generates a safe pair (ex06, → §24.6).

## 7.8 Numbers: floating-point error; `math.isclose`, `Decimal`, `Fraction`

```python
import math
from decimal import Decimal
from fractions import Fraction

print(0.1 + 0.2, int(0.29 * 100))
print(math.isclose(0.1 + 0.2, 0.3), math.isclose(1e-17, 0.0),
      math.isclose(1e-17, 0.0, abs_tol=1e-9))
print(Decimal("0.10") + Decimal("0.20"), Decimal(0.1) == Decimal("0.1"))
print(Fraction(1, 3) * 3 == 1, sum([0.1] * 10))
```

```text
0.30000000000000004 28
True False True
0.30 False
True 1.0
```

| Need | Use |
|---|---|
| Measurements, ML | `float` + `math.isclose` (default `abs_tol=0.0`: pass one near 0) |
| Money | `Decimal` from **strings** (`Decimal(0.1)` keeps the error) or integer cents (ex07) |
| Exact ratios | `Fraction` (slower) |

Since **3.12** `sum()` of floats is compensated, so `sum([0.1] * 10)` is `1.0`; 3.11 and earlier
give `0.9999999999999999`. `math.fsum` is accurate on every version.

## 7.9 Numbers: `//` and `%` with negatives; banker's rounding in `round()`

```python
print(-7 // 2, -7 % 2, 7 % -2, int(-7 / 2))
print(round(0.5), round(1.5), round(2.5), round(2.675, 2))
```

```text
-4 1 -1 -3
0 2 2 2.67
```

`//` **floors** toward −∞ and `%` takes the divisor's sign, so `a == (a // b) * b + a % b` holds
and `i % n` wraps safely; C and Java truncate toward zero. `round()` sends halves **to even**, and
2.675 is stored just below itself.

### Worked problem — C-style division and receipt rounding (ex08)

*Task.* `div_toward_zero(a, b)` truncates like C for ints of any size; `round_half_up(value,
places)` rounds a decimal string half away from zero.

*Ladder* (all O(1) for machine-size numbers). (1) `a // b`: wrong when signs differ. (2)
`int(a / b)`: `/` makes a float, wrong above 2⁵³ — move up. (3) Floor-divide the
absolute values, restore the sign. Rounding: `round(float(v), p)` fails twice (half-even, binary);
`Decimal.quantize` with `ROUND_HALF_UP` is exact.

```python
from decimal import ROUND_HALF_UP, Decimal

def div_toward_zero(a: int, b: int) -> int:
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b > 0) else -q

def round_half_up(value: str, places: int = 0) -> Decimal:
    step = Decimal(1).scaleb(-places)          # places=2 -> 0.01
    return Decimal(value).quantize(step, rounding=ROUND_HALF_UP)

print([div_toward_zero(a, b) for a, b in [(-7, 2), (7, -2), (0, -5)]])
big = 10**20 + 1
print(int(-big / 1) == -big, div_toward_zero(-big, 1) == -big)
for v, p in [("-2.5", 0), ("2.675", 2)]:
    print(v, round(float(v), p), round_half_up(v, p))
```

```text
[-3, -3, 0]
False True
-2.5 -2.0 -3
2.675 2.67 2.68
```

→ repo: `chapters/ch07_python_gotchas/solutions/ex08_rounding_and_division.py`

*Edge cases:* negative divisor, `a == 0`, ints beyond 2⁵³, negative halves.
*Wrong-but-tempting:* `math.floor(x + 0.5)` (−2.5 → −2).

## 7.10 Numbers: unbounded ints, `float('inf')`, overflow assumptions from other languages

```python
inf, nan = float("inf"), float("nan")
print(2**64, inf > 10**400, inf - inf, nan == nan, max(nan, 1), max(1, nan))
try:
    float(10**400)
except OverflowError as e:
    print("OverflowError:", e)
```

```text
18446744073709551616 True nan False nan 1
OverflowError: int too large to convert to float
```

Ints never overflow (`lo + (hi - lo) // 2` is habit, not need), but huge-int arithmetic is not
O(1) and conversion to `float` can. `inf` is a good "no answer yet" sentinel (map it back to −1).
NaN compares false, so `max` depends on argument order. Since
**3.11** (and security release 3.10.7) `str(n)`/`int(s)` raise `ValueError` beyond 4,300 digits
(`sys.set_int_max_str_digits` raises the limit). 32-bit wrap needs explicit masking (→ Ch. 21).

## 7.11 Iteration: mutating a list/dict while iterating

```python
nums = [2, 4, 6, 1]
for x in nums:
    if x % 2 == 0:
        nums.remove(x)
print(nums)                       # 4 was skipped, silently
counts = {"a": 0, "b": 2}
try:
    for k in counts:
        if counts[k] == 0:
            del counts[k]
except RuntimeError as e:
    print("RuntimeError:", e)
```

```text
[4, 1]
RuntimeError: dictionary changed size during iteration
```

The list iterator keeps an index; `remove` shifts the next item into the current slot. Dicts and
sets detect the size change and raise. Fix: rebuild (`nums[:] = [x for x in nums if x % 2]`, O(n))
or loop over `list(counts)` (ex09).

## 7.12 Iteration: exhausted generators; `zip`/`map` return iterators

```python
sq = (x * x for x in range(4))
pairs = zip("abc", [1, 2])
print(sum(sq), sum(sq), list(pairs), list(pairs))
it = iter([1, 2, 3])
print(2 in it, list(it))                 # `in` consumes up to the match
try:
    list(zip("ab", [1], strict=True))    # 3.10+
except ValueError as e:
    print("ValueError:", e)
```

```text
14 0 [('a', 1), ('b', 2)] []
True [3]
ValueError: zip() argument 2 is shorter than argument 1
```

Iterators (`zip`, `map`, `filter`, generators, files) are single-pass: a second pass silently sees nothing, and plain `zip` silently truncates
(`strict=True` is **3.10+**). Fix: `list(...)` once, or work in one pass (ex10).

## 7.13 Iteration: `for … else` semantics

```python
import math

def is_prime_buggy(n):
    for d in range(2, math.isqrt(n) + 1):
        if n % d == 0:
            return False
        else:                 # bound to the if: decides after ONE divisor
            return True
    return n >= 2

def first_divisor(n):
    for d in range(2, math.isqrt(n) + 1):
        if n % d == 0:
            break
    else:                     # runs only if the loop did not break
        return None
    return d

print([n for n in range(2, 16) if is_prime_buggy(n)], first_divisor(91), first_divisor(3))
```

```text
[2, 3, 5, 7, 9, 11, 13, 15] 7 None
```

The loop's `else` means "no `break`"; it also runs when the body never executes (`3` has an
empty range). `while … else` is the same. An early `return` is often clearer (ex11).

## 7.14 Collections: `defaultdict` creates keys on read; `Counter` subtraction drops ≤0

```python
from collections import Counter, defaultdict

index = defaultdict(list, {"cat": [1]})
print(bool(index["dog"]), sorted(index), index.get("emu"), Counter()["x"])
stock, orders = Counter(apple=2, pear=1), Counter(apple=2, pear=3)
left = stock.copy()
left.subtract(orders)
print(stock - orders, left)
```

```text
False ['cat', 'dog'] None 0
Counter() Counter({'apple': 0, 'pear': -2})
```

`d[k]` on a `defaultdict` calls the factory and **stores** the result; check with `in` or `.get`
(a `Counter` read returns 0 without inserting). `+`, `-`, `&`, `|` on Counters drop counts ≤ 0;
`.subtract()` keeps them (ex12, → §6.7).

## 7.15 Collections: `list.pop(0)` / `insert(0, x)` are O(n) — use `deque`

```python
import time
from collections import deque

def drain_time(q, pop):
    t = time.perf_counter()
    while q:
        pop(q)
    return time.perf_counter() - t

n = 30_000
fast = drain_time(deque(range(n)), deque.popleft)
slow = drain_time(list(range(n)), lambda q: q.pop(0))
print("deque 10x faster:", fast * 10 < slow)
```

```text
deque 10x faster: True
```

A list is a contiguous array: a front pop or insert moves all n references, so a BFS on
`pop(0)` is O(n²). `deque.popleft`/`appendleft` are O(1).

## 7.16 Collections: `x in list` O(n) vs set/dict O(1)

The dedupe loop `if x not in seen: seen.append(x)` looks linear but scans `seen` every time.
ex13 counts the `==` calls on n distinct items (excerpt of its output):

```text
     n    list ==   set ==
   100       4950        0
   200      19900        0
   400      79800        0
```

Doubling n quadruples the list's n(n−1)/2 comparisons; a set compares only on a hash match
(average O(1), → §6.5).

## 7.17 Collections: slicing copies; string `+=` in loops O(n²)

```python
copied = 0
def total(xs):
    global copied
    if not xs:
        return 0
    copied += len(xs) - 1
    return xs[0] + total(xs[1:])        # copies n-1 items per call

print(total(list(range(1, 101))), copied)
```

```text
5050 4950
```

Slicing inside recursion turns O(n) into O(n²); pass an index instead. Strings are immutable, so
`s += piece` may copy the whole string each time: O(n²) worst case (CPython sometimes resizes in
place — don't rely on it). `"".join(parts)` is reliably linear.

## 7.18 Collections: `deque` middle indexing is O(n)

```python
from collections import deque
from itertools import islice

d = deque(range(10))
print(d[0], d[5])
try:
    d[2:4]
except TypeError as e:
    print("TypeError:", e)
print(list(islice(d, 2, 4)))
```

```text
0 5
TypeError: sequence index must be integer, not 'slice'
[2, 3]
```

CPython's `deque` is a doubly linked list of blocks: O(1) at the ends, O(n) toward the middle, no
slicing.

## 7.19 Sorting: stability, `key` vs `cmp_to_key`, mixed types and `None`

```python
rows = [("bo", 90), ("al", 90), ("cy", None)]
try:
    sorted(rows, key=lambda r: r[1])
except TypeError as e:
    print("TypeError:", e)
xs = [3, 1, 2]
print(sorted(rows[:2], key=lambda r: r[1]), xs.sort(), xs)
```

```text
TypeError: '<' not supported between instances of 'NoneType' and 'int'
[('bo', 90), ('al', 90)] None [1, 2, 3]
```

Python 3 will not order `None` against `int` (or `int` against `str`). Sorts are stable — equal
keys keep input order, even with `reverse=True` — and `.sort()` returns `None` (→ §6.12).

### Worked problem — leaderboard with missing scores (ex16)

*Task.* Records `{"name", "score"}`, `score` possibly `None`: score descending, ties by name, `None`
last.

*Ladder* (every rung O(n log n); only correctness moves us up). (1) `key=score, reverse=True`:
`TypeError` on `None`; even without `None`, ties keep input order, not name order. (2) `key=score or -1`: a real 0 is falsy
and joins the non-finishers. (3) Tuple key `(score is None, -score, name)`: `False < True` puts
finishers first; negation gives descending numbers with ascending names. The repo adds two stable
passes (secondary key first) and `cmp_to_key`; both also handle descending *strings*.

```python
def leaderboard(records):
    def key(r):
        s = r["score"]
        return (s is None, -(s if s is not None else 0), r["name"])
    return [r["name"] for r in sorted(records, key=key)]

records = [{"name": n, "score": s} for n, s in
           [("cy", None), ("bo", 90), ("al", 90), ("ab", None), ("ed", 0)]]
print(leaderboard(records), leaderboard([]))
tempting = sorted(records, key=lambda r: r["score"] or -1, reverse=True)
print([r["name"] for r in tempting])
```

```text
['al', 'bo', 'ed', 'ab', 'cy'] []
['bo', 'al', 'cy', 'ab', 'ed']
```

→ repo: `chapters/ch07_python_gotchas/solutions/ex16_sort_with_none.py`

*Edge cases:* empty, all `None`, a 0 score, top ties. *Follow-up:* why is the comparator slowest?
(It runs O(n log n) times; a key runs n times.)

## 7.20 Heaps: min-only (negate for max); tuple tie-breaks compare next field

```python
import heapq
import itertools

jobs = [(2, {"n": "b"}), (1, {"n": "a"}), (2, {"n": "c"})]
try:
    h = list(jobs)
    heapq.heapify(h)
    print([heapq.heappop(h)[1]["n"] for _ in jobs])
except TypeError as e:
    print("TypeError:", e)
seq = itertools.count()
h = [(p, next(seq), job) for p, job in jobs]
heapq.heapify(h)
print([heapq.heappop(h)[2]["n"] for _ in jobs])
```

```text
TypeError: '<' not supported between instances of 'dict' and 'dict'
['a', 'b', 'c']
```

`heapq` is a min-heap: push `-x` for a max-heap and `heapify` a list before popping (strings need
a wrapper with reversed `__lt__`; public `heappush_max` arrives only in **3.14**). Tuples compare
field by field, so equal priorities reach the payload; a unique counter as second field makes ties
FIFO (ex14, → §6.8).

## 7.21 Recursion: ~1000 default limit, no tail-call optimisation, `sys.setrecursionlimit`

```python
import sys

def depth_tail(n, acc=0):
    return acc if n == 0 else depth_tail(n - 1, acc + 1)

print(sys.getrecursionlimit())
try:
    depth_tail(5_000)
except RecursionError as e:
    print("RecursionError:", e)
sys.setrecursionlimit(10_000)
print(depth_tail(5_000))
```

```text
1000
RecursionError: maximum recursion depth exceeded
5000
```

CPython's default limit is 1,000 frames (counting those already on the stack); it never
eliminates tail calls. Raising the limit is a patch: deeper input fails again, frames cost memory,
and recursion through C code can still overflow the C stack and crash. Use a loop or an explicit
stack (→ §14.2; ex15).

## 7.22 Caching: `lru_cache` needs hashable args; unbounded `cache` memory growth

```python
from functools import cache

@cache
def total(xs):
    return sum(xs)

try:
    total([1, 2])
except TypeError as e:
    print("TypeError:", e)
print(total((1, 2)), total.cache_info())
```

```text
TypeError: unhashable type: 'list'
3 CacheInfo(hits=0, misses=1, maxsize=None, currsize=1)
```

Arguments form the key, so they must be hashable (pass tuples). `cache` (**3.9+**) is
`lru_cache(maxsize=None)`: it never evicts, so a long-running process grows without bound.
`@cache` on a method keeps every `self` alive in its keys; cached mutable results are shared by all
callers. Fixes: a bounded `maxsize`, `cache_clear()`, or a cached helper defined inside the
function (→ §6.11, §19.2, Ch. 25).

## 7.23 Strings: `split()` vs `split(' ')`; immutability; Unicode vs bytes

```python
import unicodedata

print(" a  b ".split(), " a  b ".split(" "), "".split(","))
one, two = "café", "café"           # é vs e + combining accent
print(one == two, len(one), len(two), len(one.encode()), b"abc"[0])
print(unicodedata.normalize("NFC", two) == one)
user = {"name": "ana"}
print(f"{user["name"]}")                       # 3.12+ only (PEP 701)
```

```text
['a', 'b'] ['', 'a', '', 'b', ''] ['']
False 4 5 5 97
True
ana
```

`split()` splits on whitespace runs and drops empties; `split(" ")` keeps one empty string per
extra space. Strings are immutable (`s[0] = "b"` raises `TypeError`): build new ones. `len` counts
code points, not bytes or visible characters — normalise user text before comparing; indexing
`bytes` gives an `int`. **Version trap:** reusing the outer quote inside an f-string is legal only
from **3.12** (PEP 701); 3.10/3.11 raise `SyntaxError`. Write `f"{user['name']}"`.

## 7.24 Concurrency: GIL and optional free-threaded build; threads vs processes vs asyncio

| Workload | Tool |
|---|---|
| CPU-bound pure Python (the GIL lets one thread run bytecode at a time) | processes, NumPy |
| Blocking I/O, tens of tasks (GIL released while waiting) | threads |
| Thousands of concurrent I/O waits | `asyncio` |

The GIL does **not** make `count += 1` atomic; use a lock. The free-threaded build is experimental
in **3.13** and supported (still opt-in) in **3.14**; the default build keeps the GIL
(→ §27.5–§27.7, Ch. 28).

## 7.25 Concurrency: forgetting `await`, blocking calls in async, unbounded `gather`

```python
import asyncio
import time

async def work(blocking):
    time.sleep(0.05) if blocking else await asyncio.sleep(0.05)

async def main():
    c = work(False)                     # forgot await: nothing ran
    print(type(c).__name__)
    c.close()
    for blocking in (True, False):
        t = time.perf_counter()
        await asyncio.gather(*(work(blocking) for _ in range(4)))
        print("blocking" if blocking else "async", time.perf_counter() - t > 0.15)

asyncio.run(main())
```

```text
coroutine
blocking True
async False
```

Calling a coroutine function only builds a coroutine; unawaited, it never runs.
A blocking call freezes every task — the four `time.sleep`s ran back to back;
use `await asyncio.to_thread(f)` (**3.9+**). `gather` over 10⁵ coroutines starts them all at once:
bound it with `asyncio.Semaphore(k)`. `TaskGroup` (**3.11+**) cancels siblings on failure
(→ §28.6–§28.9).

## 7.26 Typing: hints are not enforced at runtime

```python
def double(x: int) -> int:
    return x * 2

print(double("ab"), double.__annotations__)
```

```text
abab {'x': <class 'int'>, 'return': <class 'int'>}
```

Annotations are stored, never checked. mypy/pyright flag `double("ab")` statically; at run time
use `isinstance` or a validator (→ repo:
`chapters/ch05_syntax_types_functions/solutions/ex12_check_annotations.py`).

## 7.27 Serialisation: `pickle` is unsafe on untrusted data

```python
import pickle

class Payload:
    def __reduce__(self):                 # "rebuild me by calling print(...)"
        return (print, ("code ran during pickle.loads!",))

pickle.loads(pickle.dumps(Payload()))
```

```text
code ran during pickle.loads!
```

Unpickling may call any importable callable — `os.system` as easily as `print`. Never unpickle
data you do not control; exchange JSON, sign trusted pickles (HMAC), and load checkpoints with
`torch.load(..., weights_only=True)` (→ §37.7).

## 7.28 Gotchas cumulative quiz

```python
from collections import Counter

def f(x, acc=[]):
    acc.append(x)
    return len(acc)
print(f(1), f(2))
fs = [lambda: i for i in range(3)]
print(fs[0]())
print(-7 // 2, round(3.5), round(4.5))
g = (ch for ch in "abc")
print("b" in g, list(g))
a = [1, 2]; b = a; a += [3]; a = a + [4]
print(b)
print(Counter("aab") - Counter("abc"))
print(0.1 * 3 == 0.3, sorted([3, 1, 2]).reverse())
```

<details>
<summary>Answers</summary>

```text
1 2
2
-4 4 4
True ['c']
[1, 2, 3]
Counter({'a': 1})
False None
```

By line: §7.1, 7.5, 7.9, 7.12 (`in` consumed `a`, `b`), 7.2 (`+=` mutates, `+` rebinds),
7.14, then 7.8 and 7.19.

</details>

## Interviewer's view

- **Rewarded:** naming the mechanism in one sentence; fixing the cause; separating language rules
  from CPython details.
- **Penalised:** `is` for values, `==` on floats, `pop(0)` or `x in list` in loops,
  `setrecursionlimit` as the fix.
- **Strong signal:** predicting buggy output before running it, then proving the fix on an edge case.

## Exercises

In `chapters/ch07_python_gotchas/`, all find-and-fix: each ships a `buggy_*` version (or `Buggy*` class).

| ID | Title (tier, §) | ID | Title (tier, §) |
|---|---|---|---|
| ex01 | Mutable default ★ 7.1 | ex09 | Removing while looping ★ 7.11 |
| ex02 | Shallow-copied config ★ 7.2 | ex10 | Exhausted iterator stats ★ 7.12 |
| ex03 | Grid rows move together ★ 7.3 | ex11 | Prime test gives up early ★ 7.13 |
| ex04 | Carts share items ★ 7.4 | ex12 | Phantom keys, Counter drops ◆ 7.14 |
| ex05 | Late binding, counter ★ 7.5 | ex13 | Slow deduplication ◆ 7.16 |
| ex06 | Equal but unhashable ★ 7.7 | ex14 | Max-heap and ties ★ 7.20 |
| ex07 | Bills never settle ★ 7.8 | ex15 | Recursion limit ★ 7.21 |
| ex08 | Rounding, negative division ★ 7.9 | ex16 | Leaderboard with `None` ◆ 7.19 |

## Checkpoint quiz

1. Why does `@dataclass` reject `items: list = []`?
2. May equal objects have different hashes? May unequal ones share a hash?
3. Give exact C-style division for 30-digit ints.
4. A BFS over 10⁵ nodes uses `queue.pop(0)`. Cost and fix?
5. Why is `sys.setrecursionlimit(10**6)` weak for a 10⁶-deep DFS?

<details>
<summary>Answers</summary>

1. Every instance would share the list (§7.4); it demands `default_factory`.
2. No: `a == b` must imply equal hashes. Yes: collisions are legal.
3. `q = abs(a) // abs(b)`, negated if the signs differ; never `int(a / b)` (a float).
4. O(n²): each pop shifts the rest; `deque.popleft()` gives O(n).
5. Frames cost memory and C-level recursion can still crash; use an explicit stack (§14.2).

</details>

## Summary card

- Defaults evaluate once → `None`. Class-body lists are shared → `__init__`.
- `=` aliases; `copy()` is shallow; `[[0]*n for _ in …]`.
- Closures read late → `i=i`; assignment makes a name local → `nonlocal`.
- `is` only for `None`/sentinels. `__eq__` kills `__hash__` → `frozen=True`.
- Floats: `isclose` + `abs_tol`; money `Decimal("…")`. `//` floors; `round` halves to even.
- Don't resize while iterating; iterators are one-pass; `for … else` = no `break`.
- `defaultdict[k]` inserts; `Counter -` drops ≤ 0; `pop(0)`, `x in list` are O(n).
- Tuple sort keys; `None` vs int raises. Heaps: negate, `(prio, seq, item)`.
- No TCO → explicit stack. `cache`: hashable args, unbounded.
- GIL ≠ atomic; await everything; hints don't run; never unpickle untrusted data.
