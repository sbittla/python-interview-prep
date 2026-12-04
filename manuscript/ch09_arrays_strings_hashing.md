# Chapter 9. Arrays, Strings and Hashing

**Tier:** ★ Core · **Tracks:** S, M, L · **Study time:** 5–7 hours · **Prerequisites:** Chapters 6–8

Most first-round problems are an array or a string plus one idea: a running value carried across
a pass, a dict that remembers what you have seen, or a canonical key that makes equal things
collide. Each turns an O(n²) "compare everything" answer into one pass.

**Learning objectives**

- Replace a nested-loop scan with one pass plus a running value or a hash map.
- Count, group and look up with `dict`, `defaultdict`, `Counter` and `set`, choosing hashable keys.
- Build strings in linear time and scan them from both ends or from the centre.
- Traverse matrices by row, column, diagonal and spiral, and rotate one in place.
- Use the array itself as a hash table (cyclic sort, sign marking) when O(1) space is required.

> **Recognise it**
>
> | Signal in the problem | Technique | Section |
> |---|---|---|
> | "In place", "O(1) extra space", "without division", "except self" | Write pointer; prefix/suffix passes | §9.1 |
> | "Most frequent", "anagram", "at least k times" | `Counter` / frequency array | §9.2 |
> | "Two numbers that add up to", "difference k", unsorted | Complement lookup in a dict | §9.3 |
> | "Group", "bucket", "equivalent under rearranging/shifting" | Dict keyed by a canonical signature | §9.4 |
> | "Palindrome", "reverse", "build the output string" | Two-ended scan, centre expansion, `join` | §9.5 |
> | Grid, image, "spiral", "rotate 90°", "diagonal" | Index arithmetic, shrinking bounds | §9.6 |
> | Values in `1..n` (or `0..n`), "missing", "duplicate", O(1) space | Cyclic sort / sign marking | §9.7 |
> | "Contains duplicate", "distinct", "consecutive values", unsorted | `set` membership | §9.8 |
> | "Serialize", "send over the wire", "any character allowed" | Length-prefix framing | §9.9 |

The hash-based tools rest on one fact: `dict`/`set` lookup, insert and delete are O(1) **on
average** (O(n) in a degenerate collision case). §6.5 explains why; in an interview, say "average".

## 9.1 Array traversal patterns and in-place updates

| Need | Idiom | Note |
|---|---|---|
| Index and value | `for i, x in enumerate(nums)` | |
| Neighbours | `zip(nums, nums[1:])` or `itertools.pairwise` (3.10+) | slice copies; `pairwise` doesn't |
| Running value | `best = max(best, ...)` in one pass | init from data, not 0 |
| In-place compaction | read pointer + write pointer | §10.2 teaches it |

**Do not delete while iterating** (→ §7.11): the iterator walks by index, so removing an element
skips its successor:

```python
nums = [0, 0, 1, 0, 3]
for x in nums:
    if x == 0:
        nums.remove(x)
print(nums)
```

```text
[1, 0, 3]
```

**Move zeroes** (ex01) compacts correctly: swap each non-zero into `nums[write]`, advance
`write`; O(n) time, O(1) space (lower rungs: filtered copy, O(n) space; bubbling, O(n²)).

### Worked problem 1: product of array except self

*Return `out` with `out[i]` = product of every element except `nums[i]`, without division.*

| Rung | Idea | Time | Extra space | Why move up |
|---|---|---|---|---|
| Brute | for each `i`, multiply all `j != i` | O(n²) | O(1) | 10⁵ values → 10¹⁰ multiplications |
| Improved | total ÷ `x`, zeros special-cased | O(n) | O(1) | three zero cases; division forbidden |
| Optimal | prefix products × suffix products | O(n) | O(1)* | — |

\*Besides the output list, which does not count.

Observation: `out[i] = prod(nums[:i]) * prod(nums[i+1:])`. A left-to-right pass writes the
prefix part; a right-to-left pass multiplies in a running suffix.

```python
def solve(nums: list[int]) -> list[int]:
    n = len(nums)
    out = [1] * n
    left = 1
    for i in range(n):            # out[i] = product of nums[:i]
        out[i] = left
        left *= nums[i]
    right = 1
    for i in range(n - 1, -1, -1):  # multiply in product of nums[i+1:]
        out[i] *= right
        right *= nums[i]
    return out
```

```text
[1, 2, 3, 4]       -> [24, 12, 8, 6]  agree=True
[2, 0, 5]          -> [0, 10, 0]  agree=True
[0, 0, 3]          -> [0, 0, 0]  agree=True
plain-division(wrong) on [2, 0, 5]: ZeroDivisionError: integer division or modulo by zero
```

`agree` checks brute force and the zero-aware division rung. **Wrong but tempting:** plain
`total // x`. **Edge cases:** one zero, two zeros, negatives, length 2. **Follow-ups:** "sum
except self" and "max of everything except `i`" use the same prefix/suffix pair (→ §10.8). → repo: `chapters/ch09_arrays_strings_hashing/solutions/ex02_product_except_self.py`

## 9.2 Frequency counting with dicts and `Counter`

Three ways to count (→ §6.7 for `collections`):

| Tool | Counting line | Reading a missing key |
|---|---|---|
| `dict` | `d[x] = d.get(x, 0) + 1` | `KeyError` (use `.get`) |
| `defaultdict(int)` | `d[x] += 1` | returns 0 **and inserts the key** |
| `Counter` | `Counter(iterable)` | returns 0, no insert |

```python
from collections import Counter

c = Counter("mississippi")
print(c.most_common(2))
print(Counter("listen") == Counter("silent"))
print(Counter("aab") - Counter("abbb"))
print(Counter(a=1, b=0) == Counter(a=1))   # 3.10+: missing counts as zero
```

```text
[('i', 4), ('s', 4)]
True
Counter({'a': 1})
True
```

`most_common` lists equal counts in first-seen order; subtraction drops counts ≤ 0 (→ §7.14).
For a–z only, a 26-slot list (`counts[ord(ch) - ord("a")]`) is the fixed-size alternative.

**Valid anagram** (ex03): remove each character of `s` from a list copy of `t` (O(n²)) →
`sorted(s) == sorted(t)` (O(n log n), often enough) → one balance dict, `+1` for `s`, `−1` for `t`,
all zero at the end (O(n) time, O(σ) space for σ distinct characters). Compare lengths first.

**Top-k frequent** (ex04): sorting the d distinct values by count is O(n + d log d); `heapq.nsmallest`
on `(-count, value)` is O(n + d log k). A count is at most n, so **bucket sort by frequency**
(`buckets[f]` = values seen `f` times, read from high `f`) is O(n) without a tie-break rule (→ §15.4).

## 9.3 Two-sum family with hash maps

The pattern: *for each element, ask a dict whether its partner was already seen.* Each pair is
then found exactly once, when its second member arrives.

### Worked problem 2: two sum (unsorted)

*Return indices `(i, j)`, `i < j`, with `nums[i] + nums[j] == target`; the pair with the smallest
`j` if several exist; `None` if none.*

| Rung | Idea | Time | Extra space | Why move up |
|---|---|---|---|---|
| Brute | every pair, `j`-major order | O(n²) | O(1) | n = 10⁵ → 5 × 10⁹ pairs |
| Improved | sort `(value, index)`, two pointers (§10.1) | O(n log n) | O(n) | loses "smallest `j`" without extra work |
| Optimal | one pass, dict value → first index | O(n) avg | O(n) | — |

```python
def solve(nums: list[int], target: int) -> tuple[int, int] | None:
    seen: dict[int, int] = {}            # value -> first index where it appeared
    for j, x in enumerate(nums):
        need = target - x
        if need in seen:                 # look up BEFORE inserting x
            return (seen[need], j)
        if x not in seen:                # keep the earliest index
            seen[x] = j
    return None
```

```text
nums=[2, 7, 11, 15]     target=9   -> (0, 1)  brute=(0, 1)  insert-first(wrong)=(0, 1)
nums=[3, 2, 4]          target=6   -> (1, 2)  brute=(1, 2)  insert-first(wrong)=(0, 0)
nums=[3, 3]             target=6   -> (0, 1)  brute=(0, 1)  insert-first(wrong)=(0, 0)
```

**Invariant:** `seen` holds exactly the values at indices `< j`. **Wrong but tempting:** inserting
`x` before the lookup pairs an element with itself — `3 + 3 == 6` returns `(0, 0)`. **Edge cases:** empty list, no pair, duplicates (`[3, 3]`), negatives, zero target.
**Follow-ups:** sorted input → two pointers, O(1) space (§10.1); a stream of `add`/`find` calls
(which one is O(1)?); count *subarrays* with sum k — the same lookup on prefix sums (§10.9).
→ repo: `chapters/ch09_arrays_strings_hashing/solutions/ex05_two_sum.py`

**Distinct k-difference pairs** (ex06): with `counts = Counter(nums)`, count values `x` with
`x + k` in `counts`. Trap: for `k == 0`, `x + 0` is always present, so a set-only version returns 3
for `[1, 2, 3]`; the right test is `counts[x] >= 2`.

## 9.4 Grouping (anagrams, keys by signature)

Map each item to a **canonical key** — equal exactly for items that belong together — and append
to `groups[key]`: one O(1)-average dict operation instead of comparing with every group. The key must be hashable; a list key raises
`TypeError: unhashable type: 'list'`.

| Equivalence | Key | Cost per word of length L |
|---|---|---|
| Anagrams | `"".join(sorted(w))` | O(L log L) |
| Anagrams, a–z only | `tuple` of 26 counts | O(L + 26) |
| Same letter *set* | `frozenset(w)` | O(L) |
| Shifted strings (`abc` ~ `bcd`) | `tuple((ord(b) - ord(a)) % 26 for a, b in zip(w, w[1:]))` | O(L) |

### Worked problem 3: group anagrams

*Group lowercase words that are anagrams; sort words within a group and groups by first word.*

| Rung | Idea | Time | Why move up |
|---|---|---|---|
| Brute | compare each word with one representative per group | O(n·g·L log L), g groups | O(n²·L log L) when all distinct |
| Improved | dict keyed by sorted word | O(n·L log L) | — usually stop here |
| Optimal | dict keyed by 26-count tuple | O(n·(L + 26)) | asymptotically better for long words |

```python
from collections import defaultdict


def count_key(word: str) -> tuple[int, ...]:
    counts = [0] * 26
    for ch in word:
        counts[ord(ch) - ord("a")] += 1
    return tuple(counts)               # lists are unhashable; tuples are keys


def solve(words: list[str]) -> list[list[str]]:
    groups: dict[tuple[int, ...], list[str]] = defaultdict(list)
    for w in words:
        groups[count_key(w)].append(w)
    return sorted(sorted(g) for g in groups.values())
```

```text
groups: [['ate', 'eat', 'tea'], ['bat'], ['nat', 'tan']]
edge  : [] [['']] [['', ''], ['a']]
set-key(wrong): [['aab', 'ab', 'abb']] vs [['aab'], ['ab'], ['abb']]
```

Asymptotics favour the count key,
but `sorted` runs in C: in a quick `timeit` check the sorted key won for 5- and 20-letter words and
lost at 100. Say both, then pick.
**Wrong but tempting:** `frozenset(w)` as the key merges `aab`, `ab` and `abb`. **Edge cases:**
empty list, empty strings (they form one group), duplicate words. **Follow-ups:** Unicode words
(sorted-string key); shifted strings (table above). → repo: `chapters/ch09_arrays_strings_hashing/solutions/ex07_group_anagrams.py`

## 9.5 String building, palindromes, reversal

Strings are immutable, so `s += part` *may* copy the whole string each time: O(n²) for n parts
(→ §7.17). CPython sometimes extends in place, but PEP 8 says not to rely on it. Collect parts in a
list and `"".join(parts)` once: O(total length).

| Task | Idiom |
|---|---|
| Reverse a string | `s[::-1]` |
| Reverse word order | `" ".join(s.split()[::-1])` — `split()` also drops repeated spaces |
| Keep letters/digits only, lower-cased | `"".join(ch.lower() for ch in s if ch.isalnum())` |

**Valid palindrome** (ex08): `cleaned == cleaned[::-1]` is O(n) time and O(n) space, and a fine
first answer. For O(1) space, move `lo` and `hi` inwards, skipping non-alphanumerics and comparing
`s[lo].lower()` with `s[hi].lower()`. "May delete one character" branches once: at the first
mismatch return `is_pal(lo + 1, hi) or is_pal(lo, hi - 1)` — still O(n).

**Longest palindromic substring** (ex09, ◆): every palindrome has a centre — one of n characters or
n − 1 gaps — so expand outwards from each of the 2n − 1 centres (the loop also tries one empty even centre at
the end):

```python
def expand(s: str, lo: int, hi: int) -> tuple[int, int]:
    """Grow outwards while s[lo] == s[hi]; return the final [lo, hi) bounds."""
    while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
        lo -= 1
        hi += 1
    return lo + 1, hi


def solve(s: str) -> str:
    best_lo, best_hi = 0, 0
    for c in range(len(s)):
        for lo, hi in (expand(s, c, c), expand(s, c, c + 1)):   # odd, even
            if hi - lo > best_hi - best_lo:
                best_lo, best_hi = lo, hi
    return s[best_lo:best_hi]
```

```text
'babad'              -> 'bab'          brute='bab' dp='bab'
'cbbd'               -> 'bb'           brute='bb' dp='bb'
```

Ladder: all substrings (O(n³)) → DP table `pal[i][j]` (O(n²) time and space, §19.9) → centre
expansion (O(n²) time, O(1) space). Manacher's algorithm is O(n); name it, don't code it.
Forgetting the even centre (`c, c + 1`) fails `"cbbd"`.

## 9.6 Matrix traversal: rows, columns, diagonals, spiral, rotation

A matrix is a list of row lists; `m, n = len(grid), len(grid[0])` after an emptiness check. Create
one with `[[0] * n for _ in range(m)]` — `[[0] * n] * m` repeats one row object m times (→ §7.3).

| Traversal | Idiom |
|---|---|
| Columns | `zip(*grid)` (tuples) |
| Main diagonal / anti-diagonal of a square | `grid[i][i]` / `grid[i][n - 1 - i]` |
| All diagonals | cells share `r - c` (↘) or `r + c` (↙) |

**Spiral order** (ex10) peels one ring at a time with four shrinking bounds. The two `if` guards
stop a leftover single row or column from being read twice:

```python
def solve(matrix: list[list[int]]) -> list[int]:
    out: list[int] = []
    if not matrix or not matrix[0]:
        return out
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    while top <= bottom and left <= right:
        out.extend(matrix[top][c] for c in range(left, right + 1))       # top
        out.extend(matrix[r][right] for r in range(top + 1, bottom + 1))  # right
        if top < bottom:                                                  # bottom
            out.extend(matrix[bottom][c] for c in range(right - 1, left - 1, -1))
        if left < right:                                                  # left, upwards
            out.extend(matrix[r][left] for r in range(bottom - 1, top, -1))
        top, bottom, left, right = top + 1, bottom - 1, left + 1, right - 1
    return out
```

```text
3x4   spiral=[1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]  same_as_sim=True
3x1   spiral=[1, 2, 3]  same_as_sim=True
```

The lower rung walks and turns right at an edge or visited cell: O(mn) time, but an O(mn)
`visited` grid. Test 1×n, m×1 and empty grids.

**Rotate 90° clockwise** (ex11): `new[c][n-1-r] = old[r][c]`; the copy
`[list(row) for row in zip(*grid[::-1])]` uses O(n²) extra space. In place: transpose, then reverse
each row. O(n²) time, O(1) space.

```python
def solve(matrix: list[list[int]]) -> list[list[int]]:
    n = len(matrix)
    for r in range(n):                       # 1) transpose
        for c in range(r + 1, n):            # c > r: swap each pair once
            matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]
    for row in matrix:                       # 2) mirror left-right
        row.reverse()
    return matrix
```

Starting the inner loop at `0` instead of `r + 1` swaps every pair twice and undoes the transpose.
Counter-clockwise: transpose, then reverse the row *order*. Four-cell swaps ring by ring are equally
optimal but more error-prone.

## 9.7 Cyclic sort and in-place index tricks (missing/duplicate numbers) ◆

When values are known to lie in `1..n`, the array can be its own hash table: value `v` belongs at
index `v - 1`. **Cyclic sort** swaps each value to its home; every swap puts at least one value in
its final place, so there are at most n swaps — O(n) time, O(1) space.

**First missing positive** (ex12): the answer is in `1..n+1`, so values outside `1..n` are
ignored. Ladder: try `1, 2, 3, …` with `in` on the list (O(n²)) → a set (O(n) space) or sort
(O(n log n)) → cyclic sort, then the first `i` with `nums[i] != i + 1` gives `i + 1` (`n + 1` if none).

```python
def cyclic_sort(nums: list[int]) -> list[int]:
    """Place every v in 1..n at index v-1 (values outside range stay put)."""
    n = len(nums)
    i = 0
    while i < n:
        v = nums[i]
        if 1 <= v <= n and nums[v - 1] != v:   # != v also stops duplicate loops
            nums[i], nums[v - 1] = nums[v - 1], nums[i]
        else:
            i += 1
    return nums
```

```text
cyclic sort [3, 1, 5, 4, 2]: [1, 2, 3, 4, 5]
first missing positive [3, 4, -1, 1]      -> 2  (brute=2, set=2)
```

Testing `nums[i] != i + 1` instead of `nums[v - 1] != v` loops forever on `[1, 1]` (equal values
swap endlessly). For "one duplicated, one missing" (`find_error`) the same scan works: the missing
value's slot holds the duplicate. **Sign marking** avoids swaps: on seeing `v`, negate
`nums[v - 1]`; already negative means `v` repeats; restore signs at the end. Both modify the input. If that is forbidden: for one repeated value
among n + 1 values in 1..n use Floyd (→ §10.3); for one missing value, the sum or XOR identity;
otherwise accept a set's O(n) space.

## 9.8 Set-based deduplication and membership problems

| Task | Idiom | Cost |
|---|---|---|
| Any duplicate? | `len(set(nums)) != len(nums)` | O(n) |
| First repeat, early exit | `seen` set, check before `add` | O(n) worst |
| Dedupe, keep first-seen order | `list(dict.fromkeys(nums))` | O(n) |
| Common / all / only-in-a / in exactly one | `a & b`, `a \| b`, `a - b`, `a ^ b` | O(len) |

`x in some_list` inside a loop is O(n²) overall (→ §7.16). Set order is arbitrary: sort before
printing.

**Longest consecutive run** (ex13): longest run of consecutive integers present, in any order.
Sorting gives O(n log n). The O(n) trick is to start counting only at **run starts** — values
whose predecessor is absent:

```python
def solve(nums: list[int]) -> int:
    values = set(nums)
    best = 0
    for x in values:
        if x - 1 in values:            # not a run start; someone else counts it
            continue
        y = x
        while y + 1 in values:
            y += 1
        best = max(best, y - x + 1)
    return best
```

```text
[100, 4, 200, 1, 3, 2]           longest=4 brute=4 sorted=4
[0, 3, 7, 2, 5, 8, 4, 6, 0, 1]   longest=9 brute=9 sorted=9
```

The nested `while` is O(n) in total: each value is stepped over only by the walk from its own
run start. Without the `x - 1` check it is O(n²) on `0..n-1`; iterating `nums` instead of
`values` re-walks duplicated run starts.

## 9.9 Encoding/decoding strings

### Worked problem 4: encode and decode a list of strings

*Design `encode(strs) -> str` and `decode(s) -> list[str]` with `decode(encode(x)) == x` for any
list — empty strings, delimiter characters, digits and Unicode included. L = total length.*

| Rung | Idea | Time | Why move up |
|---|---|---|---|
| Naive | `",".join(strs)` / `s.split(",")` | O(L) | wrong: `"a,b"` splits; `[]` and `[""]` collide |
| Improved | escape `\` and `,`; end items with `,` | O(L) | inspects every character; escape order is a trap |
| Optimal | length prefix: `len(s)`, `#`, then `s` | O(L) | — |

```python
def encode(strs: list[str]) -> str:
    parts = []
    for s in strs:
        parts.append(f"{len(s)}#")
        parts.append(s)
    return "".join(parts)


def decode(s: str) -> list[str]:
    out: list[str] = []
    i = 0
    while i < len(s):
        j = s.index("#", i)            # end of the length field
        length = int(s[i:j])
        start = j + 1
        out.append(s[start:start + length])
        i = start + length             # jump over the payload
    return out
```

```text
['hi', '', 'a#b']      -> '2#hi0#3#a#b'          round-trip ok: True
['12#', '#', '3']      -> '3#12#1##1#3'          round-trip ok: True
['']                   -> '0#'                   round-trip ok: True
naive comma join breaks: ['a,b', 'c'] -> ['a', 'b', 'c'] ; [] -> ['']
```

Why it works: the decoder searches for `#` only where a header starts and skips each payload by
arithmetic, so `"12#"` inside a string is harmless. Lengths count code points, as `str` slicing
does. With the escaping rung, escape the backslash *before* the comma: the other order turns `a,b` into `a\\,b`,
which decodes as `a\` and `b`. **Edge cases:** `[]`, `[""]`, strings that look like headers (`"3#abc"`), digits,
non-ASCII. **Follow-ups:** bytes on a socket → a fixed 4-byte length, `struct.pack(">I", n)`; a "rare"
delimiter (rare is not never); run-length encoding (`"aaabcc"` → `"3a1b2c"`, ex14) needs
multi-digit counts on decode.
→ repo: `chapters/ch09_arrays_strings_hashing/solutions/ex14_encode_decode_strings.py`

## 9.10 Practice set

### Exercises

Details, patterns and run commands: `chapters/ch09_arrays_strings_hashing/README.md`.

| # | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | Move zeroes | ★ | write pointer |
| ex02 | Product except self | ★ | prefix/suffix passes |
| ex03 | Valid anagram | ★ | frequency counting |
| ex04 | Top-k frequent | ★ | Counter + buckets |
| ex05 | Two sum | ★ | complement lookup |
| ex06 | K-difference pairs | ★ | Counter, `k == 0` case |
| ex07 | Group anagrams | ★ | canonical key |
| ex08 | Valid palindrome (+ one delete) | ★ | two-ended scan |
| ex09 | Longest palindromic substring | ◆ | expand around centre |
| ex10 | Spiral order, diagonals | ★ | shrinking bounds |
| ex11 | Rotate matrix | ★ | transpose + reverse |
| ex12 | First missing positive; missing and duplicate | ◆ | cyclic sort, sign marking |
| ex13 | Longest consecutive run | ★ | set, run starts |
| ex14 | Encode/decode strings; RLE | ★ | length-prefix framing |

## Interviewer's view

- **Brute force first, with its complexity**, then the observation that removes the inner loop
  ("I only need to know whether `target - x` was seen").
- **Say "average" for hash operations** and name the extra space you traded for time.
- **Name the invariant** (`seen`, `write`, the four bounds).
- **Edge cases unprompted:** empty input, one element, duplicates, negatives and zero, all equal,
  1×n matrices, empty strings.
- Penalised: `x in list` or `s +=` inside a loop, mutating while iterating.

## Checkpoint quiz

1. In two sum, what goes wrong if you insert `x` into the dict before looking up `target - x`?
2. Why is a `list` not usable as a grouping key, and what do you use instead?
3. Longest consecutive run has a `while` inside a `for`. Why is it O(n)?
4. In cyclic sort, why test `nums[v - 1] != v` rather than `nums[i] != i + 1` before swapping?
5. Why does length-prefix framing never misread a `#` inside a string?

<details>
<summary>Answers</summary>

1. An element can pair with itself: `[3, 2, 4]`, target 6 returns `(0, 0)`.
2. It is unhashable (`TypeError`). Use a tuple (count vector) or a sorted string; a `frozenset`
   loses multiplicities.
3. Walks start only at run starts (`x - 1` absent), so each value is walked over once: n steps.
4. With a duplicate, the home slot already holds `v`; the `i + 1` test swaps equal values forever.
5. It skips exactly `length` characters after each header, so it looks for `#` only in headers.

</details>

## Summary card

- **Hash map/set:** O(1) average; trade O(n) space for an inner loop. Never delete while iterating.
- **Except-self:** prefix pass × suffix pass, no division; output space doesn't count.
- **Counting:** `Counter` (missing → 0, no insert); `defaultdict` inserts on read; bucket by
  frequency for O(n) top-k.
- **Two-sum family:** look up the complement among *earlier* elements, then insert; `k == 0` and
  `x == target - x` are the traps.
- **Grouping:** dict keyed by a hashable canonical signature (sorted string, count tuple).
- **Strings:** immutable; build with `"".join(parts)`; palindromes from both ends or 2n − 1 centres.
- **Matrices:** `[[0] * n for _ in range(m)]`; `zip(*grid)` for columns; `r ± c` for diagonals;
  spiral = four bounds + two guards; rotate = transpose + reverse rows.
- **Values in 1..n:** cyclic sort or sign marking for O(1) space; read-only, one repeat → Floyd.
- **Sets:** dedupe (`dict.fromkeys` keeps order); longest run walks only from run starts.
- **Serialisation:** length prefix beats any delimiter.
