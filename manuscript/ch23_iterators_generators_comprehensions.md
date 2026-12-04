# Chapter 23. Iterators, Generators and Comprehensions

**Tier:** ★ Core · **Tracks:** S, M, L · **Study time:** 4 hours · **Prerequisites:** Chapters 5–7

Taught elsewhere: `itertools` basics (§6.10), exhausted iterators (§7.12), recursion limit
(§7.21), merging K sorted lists (§15.6).

**Learning objectives**

- Write comprehensions, and know when a loop reads better.
- Implement the iterator protocol by hand and with generators.
- Build lazy pipelines with `yield from` and `itertools`; count pulls to prove laziness.

> **Recognise it**
>
> | You hear / see | Reach for |
> |---|---|
> | "file too big for memory", "stream", "infinite sequence" | generator, lazy pipeline |
> | "nested to any depth" | `yield from` or a stack of iterators |
> | "first item that...", "stop early" | `next(genexp, default)`, `any` |
> | "batches of n", "windows", "merge streams" | `itertools`, `deque`, `heapq.merge` |

## 23.1 List, dict, set comprehensions

`[expr for x in xs if cond]` builds a list; `{k: v for ...}` a dict; `{expr for ...}` a set;
`(expr for ...)` a lazy generator (§23.4). A filter `if` goes at the end; a conditional
*expression* (`a if c else b`) in front. The loop variable does not leak out.

```python
nums = [3, 8, 1, 6, 8]
squares = [n * n for n in nums if n % 2 == 0]              # filter at the end
labels = ["even" if n % 2 == 0 else "odd" for n in nums]   # if/else in front
index = {n: i for i, n in enumerate(nums)}                 # repeated key: last wins
total = sum(n * n for n in nums)                           # genexp: no list built
print(squares, labels, index, total)
```

```text
[64, 36, 64] ['odd', 'even', 'odd', 'even', 'even'] {3: 0, 8: 4, 1: 2, 6: 3} 174
```

Same O(n) as an `append` loop, minus the accumulator. Pitfall: `[[0] * 3] * 3` shares rows
(→ §7.3).

## 23.2 Nested comprehensions and readability limits

Several `for` clauses read as nested loops, outermost first; an inner comprehension nests.

```python
matrix = [[1, 2, 3], [4, 5, 6]]
flat = [x for row in matrix for x in row]          # outer loop first, as in nested for-loops
cols = [[row[c] for row in matrix] for c in range(len(matrix[0]))]   # comprehension inside
print(flat, cols, list(zip(*matrix)))
```

```text
[1, 2, 3, 4, 5, 6] [[1, 4], [2, 5], [3, 6]] [(1, 4), (2, 5), (3, 6)]
```

**Write a loop** for more than two `for` clauses, `try/except` or side effects. Scaling trap
(ex01's `invert`): a nested comprehension rescanning the dict per distinct value is O(n·v); a
`defaultdict(list)` loop is O(n).

## 23.3 Iterator protocol: `__iter__`, `__next__`

| | Iterable | Iterator |
|---|---|---|
| Has | `__iter__` returning a **new** iterator | `__next__` + `__iter__` returning **self** |
| E.g. | `list`, `dict`, `range` | generator, `zip`, `map`, file |
| Loop twice | works | second loop is empty |

`for x in obj` calls `it = iter(obj)`, then `next(it)` until `StopIteration`. Without `__iter__`,
`iter()` falls back to `__getitem__(0, 1, …)` until `IndexError`.

```python
class Countdown:                       # ITERATOR: single use
    def __init__(self, n):
        self.current = n
    def __iter__(self):
        return self
    def __next__(self):
        if self.current <= 0:
            raise StopIteration
        self.current -= 1
        return self.current + 1

class Countdowns:                      # ITERABLE: a fresh iterator per loop
    def __init__(self, n):
        self.n = n
    def __iter__(self):
        return Countdown(self.n)

c, cs = Countdown(3), Countdowns(3)
print(list(c), list(c), list(cs), list(cs))
```

```text
[3, 2, 1] [] [3, 2, 1] [3, 2, 1]
```

O(1) memory either way. ex02 builds a re-iterable `range` clone.

## 23.4 Generators and `yield`; generator expressions

Calling a function containing `yield` returns a **generator** without running the body. Each
`next()` runs to the next `yield` and freezes the frame; the end raises `StopIteration`.

```python
from itertools import islice

def fibonacci():
    a, b = 0, 1
    while True:                    # infinite is fine: the caller decides how much to take
        yield a
        a, b = b, a + b

gen = fibonacci()                  # body has not started yet
print(next(gen), next(gen), next(gen), list(islice(gen, 5)))
```

```text
0 1 1 [2, 3, 5, 8, 13]
```

A generator expression `(x * x for x in xs)` is a lazy list comprehension: O(1) extra memory,
but no `len`, no indexing, one pass (→ §7.12). As a sole argument: `sum(x * x for x in xs)`.

**Pitfalls.** Argument checks before the first `yield` wait for the first `next()` (fix:
§23.7). Since 3.7 a `StopIteration` escaping a generator becomes `RuntimeError`.

## 23.5 `yield from` and generator pipelines

`yield from sub` re-yields everything `sub` produces, forwards `send()`/`throw()`, and evaluates
to `sub`'s `return` value (ex10 drives a running average with `send`).

**Worked problem (ex04): flatten nested lists.** Lazily yield the atoms of lists/tuples nested
to any depth; strings are atoms. n = atoms, c = containers, d = depth.

- *Rung 1:* eager recursion, `out = out + flatten(child)`: recopies `out` per child, O(n²) on a
  wide flat list.
- *Rung 2:* recursive generator with `yield from`: lazy, O(d) memory, but each item passes up
  through every enclosing generator, O((n + c)·d) time; depth past ~1000 raises `RecursionError`
  (→ §7.21).
- *Rung 3:* explicit stack of **iterators**: O(n + c) time, O(d) memory, any depth. Why move up:
  each iterator remembers its position, so it stays lazy without recursion.

```python
CONTAINERS = (list, tuple)                   # str and bytes are atoms

def flatten(value):                          # rung 2: recursive generator
    if isinstance(value, CONTAINERS):
        for item in value:
            yield from flatten(item)
    else:
        yield value

def flatten_iterative(value):                # rung 3: explicit stack of iterators
    if not isinstance(value, CONTAINERS):
        yield value
        return
    stack = [iter(value)]
    while stack:
        for item in stack[-1]:
            if isinstance(item, CONTAINERS):
                stack.append(iter(item))     # descend; resume the parent later
                break
            yield item
        else:                                # no break: top iterator exhausted
            stack.pop()

data = [1, [2, [3, (4, 5)]], "ab", [], [[[]]], 6]
print(list(flatten(data)), list(flatten_iterative(data)))
```

```text
[1, 2, 3, 4, 5, 'ab', 6] [1, 2, 3, 4, 5, 'ab', 6]
```

→ repo: `chapters/ch23_iterators_generators_comprehensions/solutions/ex04_flatten.py`

*Edge cases:* empty and nested-empty lists; a bare atom; strings (recursing into `"a"` never
ends); depth 5,000 (repo demo: rung 2 raises `RecursionError`, rung 3 does not).
*Wrong-but-tempting:* a stack of lists with `pop(0)`, O(n) per pop. One level only:
`chain.from_iterable`.

## 23.6 Lazy evaluation and memory efficiency

Lazy code works only when pulled. Prove it by counting:

```python
class Probe:                       # counts how many items are pulled through it
    def __init__(self, iterable):
        self._it, self.pulled = iter(iterable), 0
    def __iter__(self):
        return self
    def __next__(self):
        item = next(self._it)      # StopIteration propagates and ends the loop
        self.pulled += 1
        return item

eager, lazy = Probe(range(1_000_000)), Probe(range(1_000_000))
e = [s for s in [n * n for n in eager] if s > 50][0]
z = next((s for s in (n * n for n in lazy) if s > 50), None)
print(e, eager.pulled, "|", z, lazy.pulled)
```

```text
64 1000000 | 64 9
```

Eager is O(n) time and memory although the answer is ninth; lazy is O(k), O(1) extra memory;
`any`/`all` short-circuit the same way (ex09). **Stay eager** for `len`, indexing, several passes
or small data; laziness defers errors and keeps files open. ex11 lazily merges K sorted streams
with a heap of heads, O(N log k) (→ §15.6).

## 23.7 `itertools` deep dive ◆

Beyond §6.10's combinatorics and `groupby`, these lazy tools build pipelines:

| Tool | Does | Watch out |
|---|---|---|
| `islice(it, [start,] stop[, step])` | slice any iterator | no negative indices |
| `count`, `cycle`, `chain` | infinite sources; concatenate | bound infinite ones |
| `takewhile`, `dropwhile`, `compress` | prefix stop/skip; mask | `takewhile` consumes the first failing item |
| `pairwise` (3.10+), `batched` (3.12+) | windows of 2; tuples of n | `batched(..., strict=True)` is 3.13+ |
| `tee(it, n)` | n independent iterators | buffers the gap; stop using the original |

A genexp `if` *filters*; `takewhile` *stops*. A prime test over `found if p * p <= n` scans
every prime found; `takewhile(lambda p: p * p <= n, found)` stops at √n (ex03).

**Worked problem (ex05): chunked iteration.** Yield lists of n consecutive items (last may be
shorter) from *any* iterable, including infinite ones; `n < 1` raises `ValueError`.

- *Rung 1:* slicing `seq[i:i + n]`: O(N), but needs a sequence; generators fail.
- *Rung 2:* buffer + counter: any iterable, O(N) time, O(n) memory; easy to lose the tail.
- *Rung 3:* `islice` on one shared iterator: same bounds. Why move up: no counter to break.

```python
from itertools import count, islice

def chunked(iterable, n):
    if n < 1:                                 # plain function: fails at call time
        raise ValueError("n must be >= 1")
    return _chunks(iter(iterable), n)         # ONE shared iterator

def _chunks(it, n):
    while chunk := list(islice(it, n)):       # walrus (3.8+): stop on the empty chunk
        yield chunk

print(list(chunked(range(7), 3)), next(chunked(count(), 4)))
print(list(zip(*[iter(range(7))] * 3)))       # grouper trick: silently drops the tail
```

```text
[[0, 1, 2], [3, 4, 5], [6]] [0, 1, 2, 3]
[(0, 1, 2), (3, 4, 5)]
```

→ repo: `chapters/ch23_iterators_generators_comprehensions/solutions/ex05_chunked.py`

Inside a generator function the check would wait for the first `next()`. *Wrong-but-tempting:*
`islice(a_list, n)` in the loop restarts at index 0 forever. Overlapping windows:
`deque(maxlen=n)` (ex06, → §10.4).

## 23.8 Building a streaming data pipeline

**Worked problem (ex07): log pipeline.** `data/app.log` lines look like
`2024-03-01T10:00:15 ERROR GET /api/payments 500 1203`, mixed with comments, blank and corrupted
lines. Report counts by status, the first error and latency percentiles.

- *Rung 1:* `f.readlines()` plus a list per step: O(file) memory per stage.
- *Rung 2:* one function that reads, parses, filters and counts: streams, but untestable.
- *Rung 3:* generator stages over any iterable: O(1) memory per stage (`Counter`: O(distinct
  keys)). Why move up: stages are tested with plain lists and recombined per question.

```python
from collections import Counter
from pathlib import Path

LOG = Path("chapters/ch23_iterators_generators_comprehensions/data/app.log")  # run from repo root
FIELDS = ("ts", "level", "method", "path", "status", "ms")

def read_lines(path):
    with open(path, encoding="utf-8") as f:   # closed when the generator ends or is closed
        for line in f:
            yield line.strip()

def parse_records(lines):
    for line in lines:
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) != 6 or not (parts[4].isdecimal() and parts[5].isdecimal()):
            continue                          # corrupted line: skip, don't crash
        rec = dict(zip(FIELDS, parts))
        rec["status"], rec["ms"] = int(rec["status"]), int(rec["ms"])
        yield rec

def only_level(records, *levels):
    return (r for r in records if r["level"] in levels)

def count_by(records, key):
    return dict(Counter(r[key] for r in records).most_common())   # ties: first-seen order

def records():                                # a fresh pipeline per question
    return parse_records(read_lines(LOG))

print(count_by(only_level(records(), "WARN", "ERROR"), "status"))
print(next(only_level(records(), "ERROR"))["ts"])   # stops reading at line 6
```

```text
{429: 2, 500: 2, 502: 1, 404: 1, 503: 1}
2024-03-01T10:00:15
```

→ repo: `chapters/ch23_iterators_generators_comprehensions/solutions/ex07_log_pipeline.py`

The repo adds a nearest-rank `p_latency` (sorts: O(N) memory). *Edge cases:* `isdecimal`, not
`isdigit` (`"²".isdigit()` is true, `int("²")` fails); an abandoned pipeline
keeps the file open until `gen.close()` or garbage collection. *Wrong-but-tempting:* reusing one
`records` generator twice (→ §7.12). ex12's fluent `Stream` class finds the first two slow
requests after reading 10 of 26 lines.

## Interviewer's view

- **Rewarded:** precise "iterable vs iterator"; generators for input that may not fit in memory;
  `next(genexp, default)`; stages tested with plain lists.
- **Penalised:** `list()` on a stream "to be safe"; iterating a generator twice; three-clause
  comprehensions; unbounded recursion.

## Exercises

All in `chapters/ch23_iterators_generators_comprehensions/`.

| ID | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | Comprehension workout | ★ | comprehensions |
| ex02 | Countdown and re-iterable StepRange | ★ | iterator protocol |
| ex03 | Infinite Fibonacci and primes | ★ | generators, `islice`, `takewhile` |
| ex04 | Flatten nested lists | ★ | `yield from`, stack of iterators |
| ex05 | Chunked iteration | ★ | shared iterator + `islice` |
| ex06 | Windows and moving average | ★ | `deque(maxlen)`, running sum |
| ex07 | Log-file pipeline | ★ | generator stages |
| ex08 | itertools recipes | ◆ | `groupby`, `accumulate` |
| ex09 | Lazy vs eager: count the work | ★ | short-circuit, `Probe` |
| ex10 | send, return, `yield from` | ◆ | generator coroutine |
| ex11 | Merge K sorted streams | ◆ | generator + heap |
| ex12 | Streaming `Stream` class | ◆ | lazy chained stages |

## Checkpoint quiz

1. `it = iter([1, 2, 3])`. What do `list(it)` and then `list(it)` return, and why?
2. A generator function starts with `if n < 0: raise ValueError`. Why does calling it with -1 not raise?
3. Order the loops in `[(r, c) for r in range(2) for c in range(3)]`.
4. Why is a recursive `yield from` flatten slower than a stack of iterators on deep input?
5. When should you *not* make code lazy?

<details>
<summary>Answers</summary>

1. `[1, 2, 3]` then `[]`: an iterator is exhausted after one pass.
2. The call only creates the generator; the check runs on the first `next()`. Validate in a
   plain function that returns the generator.
3. `r` outer, `c` inner: (0,0), (0,1), (0,2), (1,0)…
4. Each item passes through every enclosing generator, O(depth) per item, and deep input hits
   `RecursionError`; the stack yields each item once.
5. When you need `len`, indexing or several passes, the data is small, or errors and open files
   must not be deferred.

</details>

## Summary card

- Comprehensions: filter `if` last, `a if c else b` first; more than 2 `for`s → loop.
- Iterable: `__iter__` → new iterator. Iterator: `__next__`; `__iter__` → self; one pass.
- Generators start on the first `next()`; validate arguments outside them.
- `yield from` delegates; a stack of iterators beats recursion on deep input.
- Prove laziness by counting pulls; `takewhile` stops, a genexp `if` only filters.
- Pipelines: small stages over any iterable; `with` inside the generator closes the file.
