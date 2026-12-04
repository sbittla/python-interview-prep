# Chapter 18. Backtracking

★ Core · Tracks S, M, L · Study time ≈ 6 h · Prerequisites: §14.1 (recursion, call stack),
§7.21 (recursion limit), Chapter 8 (Big-O)

**Learning objectives**

- Write choose → explore → unchoose from memory and set its three knobs per problem.
- Remove duplicates by sorting and skipping equal siblings, not by deduplicating afterwards.
- Prune with O(1) constraint checks and sorted breaks; state honest exponential bounds.

> **Recognise it**
>
> | Signal in the problem | Reach for |
> |---|---|
> | "List all" subsets / permutations / combinations / splits / valid strings | Backtracking |
> | A path through a grid that may not reuse cells | Grid DFS, mark / restore |
> | Place items under row/column/group constraints (queens, Sudoku) | Constraint backtracking |
> | Only *how many* or *the best*, with repeated subproblems | DP instead (Chapter 19) |
>
> Constraint hint: n ≤ 10–20 (or a 9 × 9 board) means exponential output is expected.

## 18.1 The backtracking template: choose → explore → unchoose

Backtracking is a depth-first walk of a *decision tree*: each node is a partial answer (the
`path`), each edge one choice. **Choose** (append, mark used), **explore** (recurse),
**unchoose** (pop, unmark) so the next sibling sees the same state. Mutating one shared `path`
costs O(1) per step; passing a fresh copy into every call costs O(n). Every problem in this
chapter is the same function with three knobs:

| Problem | Loop over | Recurse with | Record when |
|---|---|---|---|
| Subsets | `i` in `start..n−1` | `i + 1` | every node |
| Combinations (size k) | `i` in `start..n−1` | `i + 1` | `len(path) == k` |
| Combination sum (reuse) | `i` in `start..n−1` | `i` | `remaining == 0` |
| Permutations | every unused `i` from 0 | `used[i] = True` | `len(path) == n` |
| Grid search | 4 neighbours | next cell, `k + 1` | `k == len(word) − 1` |

Never looking back (the start index) is why `[1, 2]` and `[2, 1]` cannot both appear. The
repo's `trace` prints the subsets tree for `[1, 2, 3]`, one line per call — and per answer:

```text
  []
      [1]
          [1, 2]
              [1, 2, 3]
          [1, 3]
      [2]
          [2, 3]
      [3]
```

Cost = nodes × work per node (→ §22.4). Depth is at most n here, far below CPython's default
recursion limit of 1000 (→ §7.21). `itertools.combinations` and `permutations` cover the plain
cases in production; interviewers want the recursion because pruning and dedupe need it.

## 18.2 Subsets (with and without duplicates)

**Worked problem 1 — Subsets with duplicates.** Return every distinct subset of a list whose
values may repeat.

*Rung 1:* count a bitmask from 0 to 2ⁿ − 1 (bit i set ⇒ `nums[i]` is in; → §21.6), sort each
subset into a tuple, dedupe with a set: O(2ⁿ·n log n) time even when nearly all are duplicates
(`[2] * 12`: 4,096 masks built and sorted for 13 distinct subsets); the set holds only the
distinct ones. *Rung 2:* sort, then skip equal
siblings: the duplicate subtree is never entered, so the work is O(n·S) for S distinct subsets
plus the sort. Why move up: the dedupe moves from the output into the search.

```python
def subsets(nums: list[int], dedupe: bool = False) -> list[list[int]]:
    nums = sorted(nums) if dedupe else nums
    result: list[list[int]] = []
    path: list[int] = []

    def backtrack(start: int) -> None:
        result.append(path[:])                 # every node is an answer: record a COPY
        for i in range(start, len(nums)):
            if dedupe and i > start and nums[i] == nums[i - 1]:
                continue                       # equal sibling -> identical subtree
            path.append(nums[i])               # choose
            backtrack(i + 1)                   # explore: only later indices
            path.pop()                         # unchoose

    backtrack(0)
    return result


print(subsets([1, 2, 3]))
print(subsets([2, 1, 2], dedupe=True))
```

```text
[[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]
[[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]
```

Without duplicates: 2ⁿ nodes, O(n·2ⁿ) time (each copy is O(n)), O(n) extra space beyond the
output. **Wrong but tempting:** `result.append(path)` — every entry aliases one list, which ends
empty; `i > 0` instead of `i > start` — it forbids `[2, 2]` (the second 2 is a *child*, not a
sibling); skipping without sorting. Edge cases: `[]` → `[[]]`; `[2, 2, 2]` → 4 subsets.
Follow-up: count without listing (product of `count + 1` over distinct values).
→ repo: `chapters/ch18_backtracking/solutions/ex02_subsets_with_dup.py`

## 18.3 Permutations (with and without duplicates)

Every position may take any unused element, so the loop starts at 0 and a `used` list replaces
the start index; only leaves are answers. ⌊e·n!⌋ nodes, Θ(n·n!) time, O(n) extra space.
**With duplicates**, sort and force equal values into left-to-right order: inside the
permutations loop, add `if i > 0 and nums[i] == nums[i - 1] and not used[i - 1]: continue`.
`[1, 2, 1]` then yields `[[1, 1, 2], [1, 2, 1], [2, 1, 1]]`, and `[1, 1, 2, 2, 3]` yields
5!/(2!·2!·1!) = 30. Ladder: `set(itertools.permutations(nums))` generates all n! tuples (O(n·n!) time)
before deduping → the skip, O(n²·P) for P distinct permutations (or recurse over a `Counter`).
**Wrong but tempting:** dropping the `used` test (`i > 0 and nums[i] == nums[i−1]` alone) loses
valid permutations — `[1, 1, 2]` yields none; `used[i−1]` instead of `not used[i−1]` is still
correct but prunes later (1,192 calls versus 125 for `[1, 1, 1, 1, 2, 2, 2]`).
The in-place swap variant needs no `used` list but loses lexicographic order. Follow-up: next
permutation in place, O(n).
→ repo: `chapters/ch18_backtracking/solutions/ex04_permutations_unique.py`

## 18.4 Combinations and combination sum

**Combinations** (k of 1..n) record at depth k. Bound: stop the loop at
`n − (k − len(path)) + 1`, past which too few numbers remain — O(k·C(n, k)) (counts in §18.8).

**Worked problem 2 — Combination sum.** Distinct positive candidates, each usable any number of
times; list every multiset summing to `target`.

*Rung 1:* take/skip recursion on index i ("take `c[i]` again" or "move to i + 1"), unsorted, so
every branch runs until the remainder goes negative. *Rung 2:* sort, loop from `start`, and
`break` at the first candidate larger than the remainder — one comparison discards the whole
rest of the sibling range. Worst case still exponential: depth ≤ T/m for smallest candidate m,
so O(N^(T/m + 1)) nodes for N candidates; O(T/m) extra space.

```python
def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    candidates = sorted(candidates)            # enables the early break
    result: list[list[int]] = []
    path: list[int] = []

    def backtrack(start: int, remaining: int) -> None:
        if remaining == 0:
            result.append(path[:])
            return
        for i in range(start, len(candidates)):
            c = candidates[i]
            if c > remaining:
                break                          # sorted: every later candidate is too big
            path.append(c)
            backtrack(i, remaining - c)        # i, not i + 1: c may be reused
            path.pop()

    backtrack(0, target)
    return result


print(combination_sum([7, 3, 6, 2], 7), combination_sum([2, 3, 5], 8), combination_sum([2], 1))
```

```text
[[2, 2, 3], [7]] [[2, 2, 2, 2], [2, 3, 3], [3, 5]] []
```

**Wrong but tempting:** recursing from 0 (returns `[2, 2, 3]`, `[2, 3, 2]` and `[3, 2, 2]`);
`break` on unsorted input (skips valid later candidates); `i + 1` (forbids reuse).
**Combination sum II** (each element once, duplicates in input) is this listing with `i + 1`
plus the §18.2 sibling skip (the bitmask rung would face 2¹⁰⁰ subsets for 100 items, e.g. sixty 1s and forty 2s). Counting only is unbounded knapsack (→ §19.6).
→ repo: `chapters/ch18_backtracking/solutions/ex06_combination_sum.py`,
`chapters/ch18_backtracking/solutions/ex07_combination_sum_ii.py`

## 18.5 Palindrome partitioning; generate parentheses

**Palindrome partitioning.** Each level chooses *where the next piece ends*: try every `end`
with `s[start:end + 1]` a palindrome, recurse from `end + 1`, record at `start == len(s)`.
Ladder: filter all 2ⁿ⁻¹ cut patterns, O(n·2ⁿ) → backtrack with an O(n) slicing check →
precompute `is_pal[i][j] = s[i] == s[j] and (j − i < 2 or is_pal[i+1][j−1])` in O(n²)
(→ §19.9) for O(1) checks. `"a" * n` still has 2ⁿ⁻¹ answers, so the worst case stays O(n·2ⁿ);
minimum cuts is DP. → repo: `chapters/ch18_backtracking/solutions/ex08_palindrome_partitioning.py`

**Generate parentheses.** Two counters replace any validity check: append `(` while
`opened < n`, append `)` while `closed < opened`, and record at length 2n. Every branch reaches a
valid string: no dead ends. n = 3 gives `((()))`, `(()())`,
`(())()`, `()(())`, `()()()`; the counts 1, 2, 5, 14, 42, … are the Catalan numbers
Cₙ ≈ 4ⁿ / (n^1.5·√π), so O(n·Cₙ) time versus O(n·4ⁿ) for filtering all 2²ⁿ strings. Several
bracket types need a stack, not counters.
→ repo: `chapters/ch18_backtracking/solutions/ex09_generate_parentheses.py`

## 18.6 Grid search: word search

**Worked problem 3 — Word search.** Can `word` be traced through horizontally or vertically
adjacent cells, each cell used at most once?

*Rung 1:* DFS from every cell, copying a `visited` set at every step:
an O(L) copy per call. *Rung 2:* mark the cell in place (`"#"` matches no letter), recurse, restore:
O(1) state change, O(L) depth, O(R·C·4·3^(L−1)) time — after the first step at most three
neighbours are unvisited. *Rung 3 (repo):* reject early if the grid lacks enough of some letter
(`Counter`), and search the reversed word when its last letter is rarer (fewer start cells). Why move
up: copying `visited` costs O(L) per node; in-place marking costs O(1).

```python
def exist(board: list[list[str]], word: str) -> bool:
    rows, cols = len(board), len(board[0])

    def dfs(r: int, c: int, k: int) -> bool:
        if not (0 <= r < rows and 0 <= c < cols) or board[r][c] != word[k]:
            return False                       # off-grid, used ('#') or wrong letter
        if k == len(word) - 1:
            return True
        saved, board[r][c] = board[r][c], "#"  # choose: mark the cell used
        found = any(dfs(r + dr, c + dc, k + 1)
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        board[r][c] = saved                    # unchoose: restore, found or not
        return found

    return any(dfs(r, c, 0) for r in range(rows) for c in range(cols))


board = [list("ABCE"), list("SFCS"), list("ADEE")]
print([exist(board, w) for w in ["ABCCED", "SEE", "ABCB", "ABCESEEDAS"]])
print("board restored:", board == [list("ABCE"), list("SFCS"), list("ADEE")])
```

```text
[True, True, False, True]
board restored: True
```

**Wrong but tempting:** returning from inside the loop before restoring (the grid keeps `#`s); a `visited`
set never cleared on the way back, which blocks cells for *other* paths. Edge cases: one-letter
word; word longer than R·C; letter absent. Follow-up: many words at once → trie + one DFS
(→ §17.4).
→ repo: `chapters/ch18_backtracking/solutions/ex10_word_search.py`

## 18.7 N-Queens (the canonical constraint template)

**Worked problem 4 — N-Queens.** Place n queens on an n × n board so no two share a row, column
or diagonal; return every board.

Slots and values: one queen per row, choose its column. (r, c) is attacked when its column,
its `r − c` diagonal or its `r + c` anti-diagonal is taken. *Rung 1:* every column permutation,
then test diagonals: n! boards, 40,320 for n = 8. *Rung 2:* row-by-row backtracking that scans earlier queens, O(n) per check, but dead
prefixes die early. *Rung 3:* three sets make each check O(1). Why move up: the permutation rung checks
diagonals only on full boards; row-by-row search with sets kills dead prefixes in O(1).

```python
def n_queens(n: int) -> list[list[str]]:
    result: list[list[str]] = []
    cols: set[int] = set()
    diag: set[int] = set()                     # r - c is constant along a "\" diagonal
    anti: set[int] = set()                     # r + c is constant along a "/" diagonal
    placement: list[int] = []                  # placement[r] = column of row r's queen

    def backtrack(r: int) -> None:
        if r == n:
            result.append(["." * c + "Q" + "." * (n - c - 1) for c in placement])
            return
        for c in range(n):
            if c in cols or r - c in diag or r + c in anti:
                continue                       # attacked: prune before recursing
            cols.add(c); diag.add(r - c); anti.add(r + c); placement.append(c)
            backtrack(r + 1)
            cols.remove(c); diag.remove(r - c); anti.remove(r + c); placement.pop()

    backtrack(0)
    return result


print(n_queens(4))
print([len(n_queens(n)) for n in range(1, 9)])
```

```text
[['.Q..', '...Q', 'Q...', '..Q.'], ['..Q.', 'Q...', '...Q', '.Q..']]
[1, 0, 0, 2, 10, 4, 40, 92]
```

The repo's version counts 2,057 calls for n = 8 against 40,320 permutations; the bound is still
exponential (O(n!) leaves), O(n) extra space. **Wrong but tempting:** a 2D `visited` grid
updated square by square (O(n) per placement); `abs(r − c)` as the diagonal key (merges two
diagonals). Edge cases: n = 1 → one board; n = 2, 3 → none. Follow-ups: `count(n)` with three
int bitmasks (repo); symmetry (search the left half of row 0 and double; odd n adds the middle
column once).
→ repo: `chapters/ch18_backtracking/solutions/ex11_n_queens.py`

## 18.8 Pruning strategies and complexity

Pruning never changes the answer — only how much of the tree is visited.

| Strategy | Example | Effect |
|---|---|---|
| Feasibility bound | combinations: too few numbers left | cuts dead subtrees |
| Sorted early `break` | combination sum: candidate > remaining | cuts all later siblings |
| Sibling dedupe | `i > start and nums[i] == nums[i−1]` | cuts duplicate subtrees |
| O(1) constraint sets | N-Queens, Sudoku | cheaper node, earlier cut |
| Pre-check / reorder | word search letter counts, rare end first | may skip the search |
| Most-constrained first | Sudoku MRV (§18.9) | smaller tree |

The repo's combinations demo (choose k of n) counts calls with and without the bound:

```text
n=10 k= 5:   252 combos, calls without pruning=    638, with pruning=  462
n=15 k=12:   455 combos, calls without pruning=  32647, with pruning= 1820
n=20 k=18:   190 combos, calls without pruning=1048555, with pruning= 1330
```

**Stating complexity.** Branching factor b and depth d bound the tree at O(bᵈ) nodes; multiply
by the work per node and the copy at each answer. Pruning cuts the typical case, not the quoted
worst case — say so. If only *how many* or *the best* is asked and the same
`(index, remaining)` state recurs, memoise instead (→ §19.1).

## 18.9 Sudoku solver ○ (exercise ◆)

N-Queens with slots = empty cells, values = digits, and a set per row, column and 3 × 3 box
(`(r // 3) * 3 + c // 3`) for O(1) checks. The heuristic that matters is **minimum remaining
values**: fill the cell with the fewest legal digits next — a cell with zero legal digits
forces an immediate backtrack; a cell with one is forced. On the repo's
17-given puzzle, reading-order backtracking does not finish within 200,000 calls; the MRV solver
does. Return `None` for conflicting givens; never mutate the input.
→ repo: `chapters/ch18_backtracking/solutions/ex12_sudoku_solver.py`

## 18.10 Practice set

Work the exercises in order; tests cross-check every rung, several on seeded random inputs.
More: Chapter 45, problems 099–106.

## Interviewer's view

- **Name the three knobs** before coding: loop start, recursive argument, record condition.
- **Copy at record time** (`path[:]`) and restore every piece of state on the way back.
- **Dedupe in the search**, not with a set afterwards; explain `i > start`.
- **Prune and quantify:** state the exponential bound, then what pruning cuts.

## Exercises

| ID | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | Subsets + recursion-tree trace | ★ | start index |
| ex02 | Subsets with duplicates | ★ | sort, skip siblings |
| ex03 | Permutations (`used[]`, swap) | ★ | loop from 0 |
| ex04 | Permutations with duplicates | ★ | `not used[i-1]` skip; `Counter` |
| ex05 | Combinations n choose k | ★ | remaining-slots bound |
| ex06 | Combination sum (reuse) | ★ | recurse with `i`; sorted break |
| ex07 | Combination sum II | ★ | sibling skip + break |
| ex08 | Palindrome partitioning | ★ | cut points + palindrome table |
| ex09 | Generate parentheses | ★ | validity counters |
| ex10 | Word search | ★ | grid mark / restore |
| ex11 | N-Queens (boards, bitmask count) | ★ | constraint sets |
| ex12 | Sudoku solver | ◆ | constraint sets + MRV |

Index: `chapters/ch18_backtracking/README.md`.

## Checkpoint quiz

1. What do permutations change in the subsets template?
2. Why is the dedupe condition `i > start` and not `i > 0`?
3. In combination sum, what goes wrong if you recurse with `i + 1`? With `0`?
4. Why must word search restore the cell even when the word was found?
5. Why is `r + c` a valid key for anti-diagonals, and how many solutions does n = 8 have?

<details>
<summary>Answers</summary>

1. Loop from 0 over unused indices (a `used` list, not a start index); record only at length n.
2. `i > start` skips equal *siblings* only; `i > 0` also skips an equal value used as a *child*,
   losing `[2, 2]`.
3. `i + 1` forbids reuse (`[2, 2, 3]` vanishes); `0` lets the same multiset appear in several
   orders.
4. Later searches share the board; a leftover `#` corrupts them.
5. Moving down-left keeps `r + c` constant, so all squares on one anti-diagonal share it; 92.

</details>

## Summary card

- **Template:** choose → explore → unchoose on one shared `path`; record `path[:]`.
- **Knobs:** loop from `start` or from 0 + `used`; recurse with `i + 1` (once) or `i` (reuse);
  record at every node, at depth k, or at the target.
- **Duplicates:** sort, then `i > start and nums[i] == nums[i−1]` (permutations:
  `not used[i−1]`).
- **Pruning:** bounds, sorted `break`, O(1) constraint sets, constructive validity, MRV.
- **Grid:** mark `#`, recurse, restore. **N-Queens:** sets for column, `r − c`, `r + c`.
- **Counting only, repeated states:** DP.
