# Chapter 11. Binary Search and Sorting

**Tier:** ★ Core · **Tracks:** S, M, L · **Study time:** 6–8 hours · **Prerequisites:** §6.9, §6.12, Chapters 8 and 10

Binary search fits on one screen, yet off-by-ones and endless loops are common. Sorting questions
rarely ask you to re-implement `sorted`; they ask you to bend merge, partition or heap to a new
problem.

**Learning objectives**

- Write closed and half-open binary search from a stated invariant; lower/upper bound from memory.
- Recognise binary search on the answer: a monotone yes/no question over a numeric range.
- Compare merge, quick and heap sort: time, space, stability, worst case.
- Reuse the merge step (inversions) and the partition step (quickselect).

> **Recognise it**
>
> | Signal in the problem | Technique | Section |
> |---|---|---|
> | Sorted input, "O(log n)", find a value | Classic binary search | §11.1 |
> | "First/last occurrence", "insert position", "how many ≤ x" | Lower/upper bound | §11.2 |
> | "Sorted, then rotated" | Which-half-is-sorted search | §11.3 |
> | "Minimum speed/capacity such that …", "maximise the minimum" | Search on the answer | §11.4 |
> | Matrix with sorted rows (and columns) | Virtual 1D index, staircase | §11.5 |
> | "Count pairs i < j with a[i] > a[j]", stable or external sort | Merge step | §11.6 |
> | "k-th largest", "median", "k closest", one shot | Partition → quickselect | §11.13 |
> | Small integer keys or value range | Counting / bucket sort | §11.9 |
> | "Arrange to form …", overlapping intervals | Sort by a key, then scan | §11.12 |

## 11.1 Classic binary search and loop invariants

Keep an interval of candidates and halve it each step. First decide whether the interval is
**closed** `[lo, hi]` or **half-open** `[lo, hi)`; every other line follows. **Invariant
(closed):** if `target` is present, its index is in `[lo, hi]`. Loop while the interval is
non-empty; each branch excludes `mid`, which has been checked.

```python
def solve(nums: list[int], target: int) -> int:
    lo, hi = 0, len(nums) - 1
    while lo <= hi:                   # interval non-empty
        mid = (lo + hi) // 2          # Python ints never overflow
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1              # target cannot be at mid or left of it
        else:
            hi = mid - 1              # target cannot be at mid or right of it
    return -1
```

For `nums = [-3, 0, 4, 7, 9, 12, 15, 20]`:

```text
Trace for target 5:
  lo=0 hi=7 mid=3 nums[mid]=7 -> hi=mid-1
  lo=0 hi=2 mid=1 nums[mid]=0 -> lo=mid+1
  lo=2 hi=2 mid=2 nums[mid]=4 -> lo=mid+1
  lo=3 hi=2 -> empty interval, return -1
```

| Form | Start | Loop | Shrink right | Typical use |
|---|---|---|---|---|
| Closed | `hi = len - 1` | `lo <= hi` | `hi = mid - 1` | exact match |
| Half-open | `hi = len` | `lo < hi` | `hi = mid` | boundaries (§11.2) |

Ladder: linear scan O(n); recursive O(log n) with O(log n) stack; iterative O(log n), O(1).
**Wrong but tempting:** mixing forms. Closed with `while lo < hi` never checks the last
candidate (`[5]`, target 5 → −1); closed with `hi = mid` can loop forever. → repo:
`chapters/ch11_binary_search_sorting/solutions/ex01_binary_search.py`

## 11.2 Lower/upper bound, first/last occurrence (`bisect`)

With duplicates, "find the target" becomes "find a **boundary**". `lower_bound(x)` is the first
index with `nums[i] >= x` (`bisect_left`, → §6.9); `upper_bound(x)` is the first with
`nums[i] > x` (`bisect_right`), the same loop with `<=` in place of `<`. **Invariant:**
everything left of `lo` is `< x`, everything from `hi` on is `>= x`; when `lo == hi` that is the
boundary, possibly `len(nums)`.

```python
from bisect import bisect_right


def lower_bound(nums: list[int], x: int) -> int:
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < x:
            lo = mid + 1          # mid too small: boundary is right of mid
        else:
            hi = mid              # mid could be the boundary: keep it
    return lo


def solve(nums: list[int], target: int) -> list[int]:
    first = lower_bound(nums, target)
    if first == len(nums) or nums[first] != target:
        return [-1, -1]
    return [first, bisect_right(nums, target) - 1]
```

```text
first/last of 2: solve=[1, 3] bisect=[1, 3] brute=[1, 3] expand=[1, 3] count=3
```

(`nums = [1, 2, 2, 2, 5, 7, 7, 9]`.) Count = upper − lower; insert position = lower; floor and
ceiling follow after a range check. The middle rung, "find any hit, then walk outwards", is O(n)
on `[x, x, …, x]`. Without the `first == len(nums)` check, a target above the maximum raises
`IndexError`. Since 3.10, `bisect` accepts `key=`.

## 11.3 Rotated sorted arrays

### Worked problem 1: search in a rotated sorted array

*A strictly increasing list was rotated at an unknown point (`[4, 5, 6, 7, 0, 1, 2]`). Return the
index of a target or −1 in O(log n).*

| Rung | Idea | Time | Why move up |
|---|---|---|---|
| Brute | linear scan | O(n) | ignores the structure |
| Improved | find the rotation point, then `bisect` the right run | O(log n), two passes | two loops, more boundaries |
| Optimal | one pass: one half around `mid` is always sorted | O(log n), O(1) | — |

If `nums[lo] <= nums[mid]`, then `[lo..mid]` is sorted: go there when the target lies in its value
range, otherwise go right. Symmetrically for a sorted right half.

```python
def solve(nums: list[int], target: int) -> int:
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:                 # left half [lo..mid] is sorted
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:                                     # right half [mid..hi] is sorted
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
```

```text
target=0: one-pass=4 two-pass=4 brute=4
target=3: one-pass=-1 two-pass=-1 brute=-1
wrong_min_vs_lo([1, 2, 3, 4, 5]): 4 (should be 1)
wrong_strict_sorted_test([3, 1], 1): -1 (should be 1)
```

The **minimum** (rung 2's first pass): `nums[mid] > nums[hi]` → `lo = mid + 1`, else `hi = mid`.
**Wrong but tempting:** comparing with `nums[lo]` instead fails on an unrotated list (third
line); a strict `nums[lo] < nums[mid]` misjudges the one-element left half when `lo == mid`
(last line). **Edge cases:** no rotation, two elements, empty. **Follow-up:** duplicates make
`nums[lo] == nums[mid] == nums[hi]` undecidable; shrink both ends, O(n) worst case. → repo:
`chapters/ch11_binary_search_sorting/solutions/ex03_rotated_sorted_array.py`

## 11.4 Binary search on the answer (monotonic feasibility)

If a yes/no question `feasible(x)` is **monotone** (once true, true for every larger x), its
answers read `F F F T T T` and the first `T` can be binary-searched over the *range of answers*,
not over an array. Cost: O(log(range) × one check).

### Worked problem 2: minimum processing rate

*Piles of tasks must be finished within `h` hours; each hour you work on one pile at up to `k`
tasks. Return the smallest integer `k` that finishes in time.*

| Rung | Idea | Time | Why move up |
|---|---|---|---|
| Brute | try k = 1, 2, 3, … | O(max(p) · n) | max(p) = 10⁹ |
| Improved | start at ⌈sum / h⌉, a proven lower bound | same worst case | one huge pile still scans |
| Optimal | binary search the first feasible k in [1, max(p)] | O(n log max(p)) | — |

```python
from typing import Callable


def first_true(lo: int, hi: int, pred: Callable[[int], bool]) -> int:
    """Smallest x in [lo, hi] with pred(x); hi + 1 if none. pred is F..F T..T."""
    hi += 1                       # sentinel: treat hi + 1 as True
    while lo < hi:
        mid = (lo + hi) // 2
        if pred(mid):
            hi = mid              # mid works: answer is mid or left of it
        else:
            lo = mid + 1
    return lo


def hours_needed(piles: list[int], k: int) -> int:
    return sum((p + k - 1) // k for p in piles)   # integer ceil(p / k)


def solve(piles: list[int], h: int) -> int:
    return first_true(1, max(piles), lambda k: hours_needed(piles, k) <= h)
```

```text
piles [3, 6, 7, 11] h 8
  k=3: hours=10 feasible=False
  k=4: hours= 8 feasible=True
min rate (binary search): 4  brute: 4  scan from ceil(sum/h): 4
wrong floor-hours rate: 3 (too small)
```

`hi = max(piles)` suffices: each pile then takes one hour, and `h ≥ n`. **Wrong but tempting:**
`p // k` instead of a ceiling (last line); a lower bound of 0. To **maximise the minimum** the
predicate reads `T T T F F F`: search the last true with the *upper* mid `(lo + hi + 1) // 2`,
or `lo = mid` loops forever when `hi = lo + 1`. → repo:
`chapters/ch11_binary_search_sorting/solutions/ex04_binary_search_on_answer.py`

## 11.5 Binary search on 2D matrices

If each row starts after the previous row ends, the matrix *is* one sorted list of length m·n:
search indices `0..mn−1` and read `matrix[i // cols][i % cols]` (dividing by the row count only
works when square), O(log mn). If only rows and columns are sorted, the flattened list is not
(`[[1, 4], [2, 5]]`), so walk a **staircase** from the top-right: too large rules out the column,
too small rules out the row. O(m + n). (From the top-left both moves increase the value.)

```python
def search_staircase(matrix: list[list[int]], target: int) -> bool:
    r, c = 0, len(matrix[0]) - 1 if matrix else -1
    while r < len(matrix) and c >= 0:
        if matrix[r][c] == target:
            return True
        if matrix[r][c] > target:
            c -= 1                # whole column below is larger
        else:
            r += 1                # whole row to the left is smaller
    return False
```

```text
(b) flatten-search(wrong) on [[1,4],[2,5]] for 2: False  staircase: True
```

The k-th smallest binary-searches the **value** range, counting entries ≤ x by staircase. → repo:
`chapters/ch11_binary_search_sorting/solutions/ex05_search_2d_matrix.py`

## 11.6 Merge sort (and counting inversions)

Split in half, sort each half, merge with two pointers: T(n) = 2T(n/2) + O(n) = O(n log n) in
every case (→ §22.2), O(n) extra space; taking ties from the left (`<=`) makes it **stable**. It
needs no random access: its merge step is §13.5's merge of two sorted lists, so it suits linked
lists; it also suits external sorting (→ §15.6).

### Worked problem 3: count inversions

*Count pairs `i < j` with `nums[i] > nums[j]` in O(n log n).*

| Rung | Idea | Time | Why move up |
|---|---|---|---|
| Brute | check every pair | O(n²) | n = 10⁵ → 5 × 10⁹ pairs |
| Improved | insertion sort; each shift undoes one inversion | O(n + inversions), O(n²) worst | reversed input |
| Optimal | count inside merge sort's merge | O(n log n) | — |

When `right[j]` is taken while `left[i:]` remains, it is smaller than **all** `len(left) - i`
remaining left items, which all came before it.

```python
def count_inversions(nums: list) -> int:
    def sort_count(a: list) -> tuple[list, int]:
        if len(a) <= 1:
            return list(a), 0
        mid = len(a) // 2
        left, inv_l = sort_count(a[:mid])
        right, inv_r = sort_count(a[mid:])
        out, i, j, inv = [], 0, 0, inv_l + inv_r
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:              # ties: left first (stable, not inverted)
                out.append(left[i])
                i += 1
            else:
                out.append(right[j])
                inv += len(left) - i             # right[j] jumps every remaining left item
                j += 1
        out.extend(left[i:])
        out.extend(right[j:])
        return out, inv

    return sort_count(nums)[1]
```

```text
inversions [2, 4, 1, 3, 5]: merge=3 brute=3 insertion=3 strict-less(wrong)=3
inversions [1, 1, 1]: merge=0 brute=0 insertion=0 strict-less(wrong)=3
inversions [3, 1, 3, 1]: merge=3 brute=3 insertion=3 strict-less(wrong)=5
```

**Wrong but tempting:** `left[i] < right[j]` sends ties right, counting equal pairs (last column)
and breaking stability; `inv += 1` counts one per jump instead of one per item jumped.
**Follow-ups:** "count smaller numbers after self" (same merge, carry indices); bubble sort's swap
count equals the inversions. → repo:
`chapters/ch11_binary_search_sorting/solutions/ex06_merge_sort_inversions.py` (also bottom-up)

## 11.7 Quick sort and partition schemes

Partition around a pivot (smaller left, larger right), then sort both sides. With a **random**
pivot: expected O(n log n), worst O(n²), O(log n) expected stack, in place, **not** stable.
**Lomuto** keeps the pivot at `a[hi]` and grows a "< pivot" prefix; the pivot ends at its final
index `p`.

```python
import random

rng = random.Random(0)                    # seeded: deterministic runs


def partition_lomuto(a: list, lo: int, hi: int) -> int:
    pivot = a[hi]
    i = lo                                # a[lo:i] < pivot, a[i:j] >= pivot
    for j in range(lo, hi):
        if a[j] < pivot:
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi] = a[hi], a[i]             # pivot to its final slot
    return i


def quick_sort(a: list, lo: int, hi: int) -> None:
    if lo < hi:
        r = rng.randint(lo, hi)           # random pivot: sorted input is not a worst case
        a[r], a[hi] = a[hi], a[r]
        p = partition_lomuto(a, lo, hi)
        quick_sort(a, lo, p - 1)
        quick_sort(a, p + 1, hi)
```

```text
Lomuto partition of [3, 6, 1, 8, 2, 9, 2] around pivot 2: [1, 2, 3, 8, 2, 9, 6], pivot index 1
wrong_hoare_split([2, 3, 1]): [2, 1, 3]
```

Ladder: a first-element pivot with list comprehensions is short but O(n) space per level and
O(n²) on sorted input; random-pivot Lomuto is still O(n²) when all keys are equal; a **three-way** partition
(`< | == | >`, → §10.2) finishes equal keys in one pass. **Hoare** moves two indices inward and
usually swaps less, but returns a split `j`, not the pivot's index: recurse on `[lo, j]` and
`[j + 1, hi]`; Lomuto's `p − 1` bounds leave an item unsorted (last line). Recursing into the
smaller side and looping on the larger one (ex07's `quick_sort_lomuto`) bounds the stack at
O(log n) even in the worst case. → repo:
`chapters/ch11_binary_search_sorting/solutions/ex07_quick_sort.py`

## 11.8 Heap sort

Keep a max-heap inside the list (children of `i` at `2i + 1`, `2i + 2`; → §15.1). Build it
bottom-up, then repeatedly swap the root into the last heap slot and sift the new root down.

```python
def sift_down(a: list, i: int, size: int) -> None:
    while True:
        largest, left, right = i, 2 * i + 1, 2 * i + 2
        if left < size and a[left] > a[largest]:
            largest = left
        if right < size and a[right] > a[largest]:
            largest = right
        if largest == i:
            return
        a[i], a[largest] = a[largest], a[i]
        i = largest


def heap_sort(a: list) -> None:
    for i in range(len(a) // 2 - 1, -1, -1):  # build: last internal node down to root
        sift_down(a, i, len(a))
    for end in range(len(a) - 1, 0, -1):
        a[0], a[end] = a[end], a[0]           # max to its final slot
        sift_down(a, 0, end)                  # heap is now a[:end]
```

```text
input: [4, 10, 3, 5, 1]
max-heap built : [10, 5, 3, 4, 1]
heap=[5, 4, 3, 1] | sorted=[10]
```

O(n log n) **worst case**, O(1) extra space, not stable. The build is O(n): most nodes sit near
the bottom and sift only a level or two. Scattered memory access usually makes it slower than
quick sort in practice. **Wrong but tempting:** building from the root forwards (ex08: `[1..7]`
ends with 3 at the root); sifting over the whole list instead of `a[:end]`.

## 11.9 Counting sort and bucket sort ◆

Comparison sorts need Ω(n log n) comparisons in the worst case. With small integer keys, count
each value and write the values back in order: O(n + k) for a range of k values (useless when
the value range k ≫ n), offsetting
indices by `min(nums)`. Forget the offset and Python does not raise: `counts[-1]` is the *last*
slot, so negatives are silently miscounted.

```text
counting sort: [-1, -1, 0, 2, 3, 4, 4] | matches sorted(): True
wrong_no_offset([2, -1, 0]): [0, 2, 2]
```

To sort records **stably**, prefix-sum the counts into start slots and place records left to
right; radix sort relies on it. **Bucket sort** spreads floats in [0, 1) over n buckets and
sorts each: expected O(n) on uniform data. Top-k frequent uses frequency buckets (→ §15.4).

## 11.10 Radix sort ○

LSD radix sort runs one stable counting sort per digit, least significant first: O(d·(n + b))
for d digits in base b. It works *because* each pass is stable; running the passes
most-significant first leaves the list sorted by the units digit only. → repo:
`chapters/ch11_binary_search_sorting/solutions/ex10_radix_sort.py`

## 11.11 "Know these" page: bubble, selection, insertion sort ○

| Sort | Best / worst | Swaps or writes | Stable | Use |
|---|---|---|---|---|
| Bubble (early exit) | O(n) / O(n²) | one swap per inversion | yes | teaching only |
| Selection | O(n²) / O(n²) | ≤ n − 1 swaps | **no** | fewest writes |
| Insertion | O(n) / O(n²) | one shift per inversion | yes | tiny or nearly sorted input; online |

Selection's long swap breaks stability: ex11 turns `[2a, 2b, 1c]` into `[1c, 2b, 2a]`.

## 11.12 Sort-based patterns: custom comparators, sorting then scanning

Many problems become a linear scan after the right sort. Python's sort is stable and calls `key`
once per element (→ §6.12). A tuple key sorts by several fields; negation reverses one:
`sorted(rows, key=lambda r: (r.dept, -r.salary, r.name))`. When only a pairwise rule exists, wrap
a comparator with `functools.cmp_to_key`. **Largest number:** put `a` before `b` when
`a + b > b + a` as strings.

```python
from functools import cmp_to_key


def largest_number(nums: list[int]) -> str:
    strs = [str(x) for x in nums]

    def cmp(a: str, b: str) -> int:
        if a + b > b + a:
            return -1                 # a should come first
        return 1 if a + b < b + a else 0

    strs.sort(key=cmp_to_key(cmp))
    result = "".join(strs)
    return "0" if result and result[0] == "0" else result
```

```text
largest number [3, 30, 34, 5, 9]: '9534330' brute='9534330'
largest number [0, 0]: '0' brute='0'
wrong (plain string sort): 9534303
```

A plain descending string sort puts "30" before "3". **Sort then scan:** merge intervals (sort by
start, extend the last with `max(end)`; → §17.6), h-index.

## 11.13 Quickselect (Kth element) ◆

### Worked problem 4: k-th largest element

*Return the k-th largest value of an unsorted list; duplicates count separately.*

| Rung | Idea | Time, space | Why move up |
|---|---|---|---|
| Brute | sort descending, take index k − 1 | O(n log n), O(n) | sorts what you don't need |
| Improved | min-heap of size k; root is the answer (→ §15.3) | O(n log k), O(k) | best for streams |
| Optimal | quickselect: partition, keep ONE side | O(n) expected, O(n) copy | — |

The k-th largest sits at ascending index n − k. Partition around a random pivot and continue
only in the side holding that index: n + n/2 + … = O(n) expected, O(n²) worst. A three-way
partition stops once the index falls in the `== pivot` block, so duplicates cannot degrade it.

```python
import random


def kth_largest(nums: list[int], k: int, seed: int = 0) -> int:
    a, rng = list(nums), random.Random(seed)    # copy: don't mutate the caller's list
    target, lo, hi = len(a) - k, 0, len(a) - 1
    while True:
        pivot = a[rng.randint(lo, hi)]
        lt, i, gt = lo, lo, hi                  # Dutch flag partition of a[lo..hi]
        while i <= gt:
            if a[i] < pivot:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif a[i] > pivot:
                a[i], a[gt] = a[gt], a[i]
                gt -= 1
            else:
                i += 1
        if target < lt:
            hi = lt - 1                         # answer is among the smaller values
        elif target > gt:
            lo = gt + 1                         # answer is among the larger values
        else:
            return pivot                        # target index is inside the == block
```

For `[3, 2, 1, 5, 6, 4]`; duplicates `[3, 2, 3, 1, 2, 4, 5, 5, 6]`; all equal `[7] * 10`:

```text
k=2: quickselect=5 heap=5 sort=5
duplicates, k=4: 4 4 4
all equal, k=3: 7
```

**Wrong but tempting:** seeking index k − 1 in ascending order (the k-th *smallest*); a two-way
partition on all-equal input (O(n²)); a *max*-heap of size k. **Follow-ups:** k closest points
(quickselect on squared distance), median, guaranteed O(n) via median-of-medians (name it, rarely
coded). → repo: `chapters/ch11_binary_search_sorting/solutions/ex13_quickselect.py`

## 11.14 Practice set

ex14 searches *implicit* monotone properties: **peak** (if `nums[mid] < nums[mid + 1]`, a peak
lies right); **integer square root** (first y with y² > x, minus one); **duplicate** by counting
values ≤ mid (Floyd is §10.3); **median of two sorted lists**,
O(log min(m, n)): binary-search how many items the left half takes from the shorter list.

### Exercises

Patterns and run commands: `chapters/ch11_binary_search_sorting/README.md`.

| # | Title | Tier | # | Title | Tier |
|---|---|---|---|---|---|
| ex01 | Classic binary search | ★ | ex08 | Heap sort | ★ |
| ex02 | First/last position | ★ | ex09 | Counting and bucket sort | ◆ |
| ex03 | Rotated sorted array | ★ | ex10 | Radix sort | ○ |
| ex04 | Binary search on the answer | ★ | ex11 | Bubble, selection, insertion | ○ |
| ex05 | Search a 2D matrix | ★ | ex12 | Largest number, intervals, h-index | ★ |
| ex06 | Merge sort, inversions | ★ | ex13 | K-th largest (quickselect) | ◆ |
| ex07 | Quick sort, three partitions | ★ | ex14 | Peak, sqrt, duplicate, median | ◆ |

## Interviewer's view

- **Name the interval form and invariant** first; dry-run 1- and 2-element inputs.
- **Spot search on the answer** and say why the predicate is monotone.
- **Know the sort table**; adapt merge or partition rather than recite a sort.

## Checkpoint quiz

1. A closed-interval search uses `while lo < hi`. Which input breaks it?
2. How do you count occurrences of `x` in a sorted list in O(log n)?
3. For the rotated-array minimum, why compare `nums[mid]` with `nums[hi]`, not `nums[lo]`?
4. Why does the inversion count add `len(left) - i`, not 1?
5. Quickselect is O(n) expected. Why is quick sort not?

<details>
<summary>Answers</summary>

1. `[5]` with target 5: the loop never runs, so it returns −1.
2. `bisect_right(nums, x) - bisect_left(nums, x)`.
3. `nums[hi]` is always in the right-hand run; `nums[lo]` may be in either (an unrotated list
   fails).
4. `right[j]` is smaller than every remaining `left[i:]` item, each of which came before it.
5. Quick sort recurses into **both** sides (O(n) per level, log n levels); quickselect keeps one:
   n + n/2 + … ≤ 2n.

</details>

## Summary card

- **Binary search:** closed (`<=`, `mid ± 1`) or half-open (`<`, `hi = mid`); never mix.
- **Boundaries:** lower = first `>= x`, upper = first `> x`; count = upper − lower.
- **Rotated:** one half is sorted; the minimum compares with `nums[hi]`.
- **On the answer:** monotone predicate over the answer range; maximise → upper mid.
- **Matrix:** `i // cols, i % cols`, or a staircase from the top-right.
- **Merge sort:** O(n log n) always, O(n) space, stable; its merge counts inversions.
- **Quick sort:** random pivot, O(n²) worst, not stable; three-way for duplicates.
- **Heap sort:** O(n log n) worst, O(1) space, not stable.
- **Counting/radix:** small or fixed-width keys; offset negatives; stable passes.
- **Quickselect:** one side only, O(n) expected; size-k heap for streams.
