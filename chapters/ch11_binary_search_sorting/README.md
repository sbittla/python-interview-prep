# Chapter 11 — Binary Search and Sorting

Manuscript: `manuscript/ch11_binary_search_sorting.md`

Every solution implements the rungs of its approach ladder (brute force → improved → optimal) and
at least one *wrong-but-tempting* variant (`wrong_*`) or documents one in its docstring. Every test
file cross-checks the rungs against each other (or against `sorted`, `bisect`, `math.isqrt`) on
seeded random inputs, plus explicit edge cases.

| # | File | Title | Tier | Section | Pattern |
|---|---|---|---|---|---|
| 01 | `ex01_binary_search.py` | Classic binary search, closed and half-open | ★ Core | 11.1 | exact-match search, loop invariant |
| 02 | `ex02_first_last_position.py` | First/last position; lower and upper bound | ★ Core | 11.2 | boundary search, `bisect` |
| 03 | `ex03_rotated_sorted_array.py` | Rotated sorted array: minimum and search | ★ Core | 11.3 | "which half is sorted?" |
| 04 | `ex04_binary_search_on_answer.py` | Minimum rate, minimum capacity, max-min gap | ★ Core | 11.4 | binary search on a monotone predicate |
| 05 | `ex05_search_2d_matrix.py` | Search a sorted matrix; k-th smallest | ★ Core | 11.5 | virtual 1D index, staircase, value-space search |
| 06 | `ex06_merge_sort_inversions.py` | Merge sort; count inversions | ★ Core | 11.6 | divide and conquer, merge step |
| 07 | `ex07_quick_sort.py` | Quick sort: Lomuto, Hoare, three-way | ★ Core | 11.7 | partition around a pivot |
| 08 | `ex08_heap_sort.py` | Heap sort in place | ★ Core | 11.8 | array-backed max-heap |
| 09 | `ex09_counting_bucket_sort.py` | Counting sort, bucket sort, top-k frequent | ◆ Extended | 11.9 | non-comparison sort, buckets |
| 10 | `ex10_radix_sort.py` | LSD radix sort (ints and strings) | ○ Reference | 11.10 | stable digit passes |
| 11 | `ex11_simple_sorts.py` | Bubble, selection, insertion sort | ○ Reference | 11.11 | quadratic sorts, stability |
| 12 | `ex12_sort_patterns.py` | Largest number, merge intervals, h-index | ★ Core | 11.12 | comparator / key, sort then scan |
| 13 | `ex13_quickselect.py` | K-th largest element | ◆ Extended | 11.13 | quickselect, size-k heap |
| 14 | `ex14_practice_set.py` | Peak, integer sqrt, duplicate, median of two lists | ◆ Extended | 11.14 | implicit monotone property |

## How to run

```bash
.venv/Scripts/python chapters/ch11_binary_search_sorting/solutions/ex04_binary_search_on_answer.py
.venv/Scripts/python -m pytest chapters/ch11_binary_search_sorting                          # reference solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch11_binary_search_sorting         # your stubs
.venv/Scripts/python tools/run_all.py --chapter 11                                          # regenerate outputs/
```

Stubs in `exercises/` keep the same signatures and `main()`; implement the bodies that raise
`NotImplementedError`. The `wrong_*` functions are left implemented on purpose: run them to see
how they fail (some call a function you must implement first).
