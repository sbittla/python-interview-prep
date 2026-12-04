# Chapter 20. Greedy

★ Core · Tracks S, M, L · Study time ≈ 4 h · Prerequisites: Ch. 15 (heaps), 17 (intervals), 19 (DP)

**Learning objectives**

- Justify a greedy choice in two sentences, or break it with a counterexample.
- Solve intervals, reach, running balance, two passes and heap greedies.
- Tell greedy from DP.

> **Recognise it**
>
> | Signal in the prompt | Reach for |
> |---|---|
> | "most non-overlapping", "fewest to remove", arrows | sort by **end** (§20.2) |
> | "can you reach", "fewest jumps" | furthest reach, BFS layers (§20.3) |
> | circular route, running balance | restart after a negative prefix (§20.4) |
| rule toward both neighbours | left pass, right pass (§20.4) |
> | "as many pieces as possible", per-letter rule | cut at last occurrence (§20.5) |
> | "no two adjacent equal", cooldown | max-heap of counts (§20.6) |
> | coins, 0/1 items, weighted intervals | usually DP (§20.7) |

## 20.1 When greedy works: exchange argument intuition

Greedy makes the locally best choice, never undoes it, and solves what is left. It is correct
when **some optimal answer starts with the greedy pick** and the rest is the same problem,
smaller. Three proof shapes cover interviews:

| Proof | Say this | Used in |
|---|---|---|
| **Exchange** | "Swap an optimal answer's first choice for mine: still valid, no worse." | §20.2, §20.7, §20.8 |
| **Stays ahead** | "After k steps my partial answer is at least as good as anyone's." | §20.3 |
| **Bound met** | "No valid answer beats X; mine achieves X." | §20.4 (candy), §20.5, §20.6 |

Try to *break* a rule before coding: one counterexample kills a greedy; passing examples prove
nothing. Brute-forcing all small inputs finds counterexamples fast.

## 20.2 Interval scheduling and activity selection

**Worked problem 1 — most meetings one person can attend** (half-open `[start, end)`); fewest
cancellations = n − that number.

1. **Brute force** — every subset: O(2ⁿ · n log n).
2. **DP** — sort by end, `best[i] = max(best[i−1], 1 + best[p(i)])`, `p` via `bisect`:
   O(n log n); only weights need it.
3. **Greedy** — sort by end; take each meeting starting at or after the last taken end.
   O(n log n) time, O(n) space for the sorted copy.

```python
def max_meetings(intervals: list[tuple[int, int]]) -> int:
    count, last_end = 0, float("-inf")
    for start, end in sorted(intervals, key=lambda iv: iv[1]):   # by END
        if start >= last_end:                  # half-open: touching is allowed
            count, last_end = count + 1, end
    return count


print(max_meetings([(1, 4), (3, 5), (0, 6), (5, 7), (8, 9), (5, 9)]),
      max_meetings([(0, 10), (1, 2), (3, 4)]), max_meetings([]))
```

```text
3 2 0
```

**Exchange argument.** Let g end first and o₁, o₂, … be any optimal schedule sorted by end. g
ends no later than o₁, so replacing o₁ by g causes no conflict (g's end ≤ o₁'s end ≤ o₂'s
start) and keeps the size. So some optimal answer contains g; recurse on the meetings starting
at or after g's end, exactly as the loop does.

**Wrong but tempting** (refuted in ex01): earliest start (`(0, 10)` blocks the two short meetings
counted above), shortest first (`(4, 7)` straddles `(0, 5)` and `(6, 11)`), fewest conflicts.
**Edge cases:** empty, duplicates, touching ends, closed intervals (`>`, → §17.7). Weights →
DP rung; fewest rooms for all → §15.8. **Minimum arrows** (closed balloons) is the
same sweep: shoot at the first unburst balloon's end; skip balloons with `x1 <= arrow`.
→ repo: `chapters/ch20_greedy/solutions/ex01_activity_selection.py`

## 20.3 Jump game I/II

**Worked problem 2.** `nums[i]` is the longest jump from `i`. (I) Can you reach the last index?
(II) In how few jumps?

1. **DP** — `ok[i]` / `best[i]` from every earlier `j` with `j + nums[j] >= i`: O(n²), O(n).
2. **Greedy (I)** — only the maximum reach matters, not which j got there: track
   `furthest = max(furthest, i + nums[i])`; fail once `i > furthest`. O(n), O(1).
3. **Greedy (II)** — indices reachable in exactly k jumps form a window (a BFS layer, no
   queue); the next ends at the furthest reach from it. O(n), O(1).

```python
def min_jumps(nums: list[int]) -> int:
    jumps, layer_end, furthest = 0, 0, 0
    for i in range(len(nums) - 1):             # never jump FROM the last index
        furthest = max(furthest, i + nums[i])
        if i == layer_end:                     # layer `jumps` fully scanned
            if furthest <= i:
                return -1                      # next layer is empty: stuck
            jumps, layer_end = jumps + 1, furthest
    return jumps


print([min_jumps(a) for a in ([2, 3, 1, 1, 4], [3, 2, 1, 0, 4], [0], [2, 3, 1, 1, 2, 4, 2, 0, 1, 1])])
```

```text
[2, -1, 0, 4]
```

**Stays ahead:** after k jumps nobody stands beyond `layer_end`, so the first layer covering the
end is optimal. **Wrong but tempting:** always taking the longest hop (`[2, 3, 1, 1, 4]`: 3
jumps, not 2); looping to `len(nums)`: a layer ending exactly on the last index opens one more
— an extra jump (`[2, 3, 1, 1, 4]` → 3) or a false −1 when `nums[-1] == 0` (`[0]`, `[1, 0]`).
Jump Game III (exactly ±`nums[i]`) is graph search.
→ repo: `chapters/ch20_greedy/solutions/ex02_jump_game.py`

## 20.4 Gas station, candy distribution

**Worked problem 3 — gas station.** Station i gives `gas[i]`; driving to i + 1 (mod n) costs
`cost[i]`; the tank starts empty. Return a start that completes the lap, or −1.

1. **Brute force** — simulate a lap from every start: O(n²), O(1).
2. **Greedy** — one dry run rules out every start in its stretch, so stop re-simulating:
   when the `tank` goes negative at i, restart at i + 1. Negative grand total → −1. O(n), O(1).

```python
def start_station(gas: list[int], cost: list[int]) -> int:
    total = tank = start = 0
    for i, (g, c) in enumerate(zip(gas, cost)):
        total += g - c
        tank += g - c
        if tank < 0:                  # no start in [start, i] gets past i
            start, tank = i + 1, 0
    return start if total >= 0 else -1


print(start_station([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]),
      start_station([2, 3, 4], [3, 4, 3]),
      start_station([5], [4]))
```

```text
3 -1 0
```

**Why skipping is safe.** The tank was ≥ 0 on reaching any s in (start, i]; starting at s
with 0 is no better, so s also runs dry by i. Wrap-around: every tail of the dropped stretch
`[j, start)` has a negative sum, so on reaching station j < start the tank is total − (that
tail) > 0, and back at `start` it is total ≥ 0. **Wrong but tempting:** omitting the total check.

**Candy.** Everyone gets ≥ 1; outrating a neighbour earns more than that neighbour; minimise
the total. A left pass sets `candy[i] = candy[i−1] + 1` on a rise; a right pass sets
`candy[i] = max(candy[i], candy[i+1] + 1)` on a fall. Each value is then the longer rising run
ending there (from either side), a lower bound every valid answer meets, so the total is
minimal. O(n) time and space; fix-until-stable is O(n²). Equal neighbours impose nothing
(`[1, 2, 2]` → 4). **Wrong but tempting:** one pass — `[5, 4, 3, 2, 1]` gets all 1s.
→ repo: `chapters/ch20_greedy/solutions/ex03_gas_station.py`, `chapters/ch20_greedy/solutions/ex04_candy.py`

## 20.5 Partition labels

Cut a string into as many pieces as possible, each letter in one piece. Build
`last = {ch: i for i, ch in enumerate(s)}` (later indices overwrite earlier ones); sweep with
`end = max(end, last[ch])` and cut whenever `i == end`: `"abacbdefegde"` → `[5, 7]`. O(n)
time, O(alphabet) space; testing every cut with set intersection is O(n²). The greedy cuts at
**every** position no letter crosses, and a valid partition can cut only there, so none has
more pieces. It is merge intervals (→ §17.6) on each letter's span. **Wrong but tempting:**
cutting when the *current* letter's last copy is reached, ignoring the running max:
`"abacbdefegde"` → `[3, 1, 1, 3, 2, 1, 1]`, splitting the b's.
→ repo: `chapters/ch20_greedy/solutions/ex05_partition_labels.py`

## 20.6 Greedy with heaps (reorganise string, task scheduler)

**Worked problem 4 — reorganise string** so no two neighbours are equal, or return `""`.

1. **Brute force** — try permutations: O(n! · n).
2. **Heap greedy** (negate counts, §15.2) — place the most frequent character that isn't
   the previous one; hold the just-used one out for a step. O(n log k), k distinct.

```python
import heapq
from collections import Counter


def reorganize(s: str) -> str:
    counts = Counter(s)
    if counts and max(counts.values()) > (len(s) + 1) // 2:
        return ""                              # pigeonhole: impossible
    heap = [(-c, ch) for ch, c in counts.items()]   # max-heap, ties alphabetical
    heapq.heapify(heap)
    out, held = [], None                       # held: last char, barred this step
    while heap:
        c, ch = heapq.heappop(heap)
        out.append(ch)
        if held:
            heapq.heappush(heap, held)         # barred char is allowed again
        held = (c + 1, ch) if c + 1 < 0 else None
    return "".join(out)


print(reorganize("aaabbc"), repr(reorganize("aaab")), reorganize("vvvlo"))
```

```text
ababac '' vlvov
```

**Wrong but tempting:** alternating sorted letters, ignoring counts; pushing the used
character straight back (it is popped again at once).

**Task scheduler** (≥ n ticks between equal tasks; count idles too). Simulation adds
a cooldown queue (ex07, O(T log k), T = answer). With top frequency f shared by m tasks, those
tasks force f − 1 frames of width n + 1 plus a last frame of width m:

```text
AAABBB, n = 2:   [A B _] [A B _] [A B]   ->  (3 - 1) * (2 + 1) + 2 = 8
```

Answer = `max(len(tasks), (f - 1) * (n + 1) + m)`, O(N). Both terms are lower bounds and the
simulation meets the larger (ex07 tests this). Forgetting `m` is the usual bug.
→ repo: `chapters/ch20_greedy/solutions/ex06_reorganize_string.py`, `chapters/ch20_greedy/solutions/ex07_task_scheduler.py`

## 20.7 Greedy vs DP: how to tell

Greedy when an exchange shows the choice never needs undoing (fractional knapsack, unweighted
intervals); DP (Ch. 19) when choices interact (0/1 knapsack, weighted intervals).

**Coins:** largest-first is optimal only for *canonical* systems such as 1/5/10/25 (DP: §19.6).
**Knapsack:** ratio order is optimal for splittable items (swapping lower-ratio mass for
higher never loses), wrong for 0/1. ex08 scans amounts 1–100, then runs items `(60, 10),
(100, 20), (120, 30)`, capacity 50 (output excerpt):

```text
  [1, 5, 10, 25]: canonical up to 100
  [1, 3, 4]: first failure at 6: greedy 3, optimal 2
  [1, 7, 10]: first failure at 14: greedy 5, optimal 2
  fractional greedy        : 240.0
  0/1 greedy by ratio      : 160
  0/1 dynamic programming  : 220
```

Ratio-greedy strands 20 units of capacity; the two heavier items fill all 50.
→ repo: `chapters/ch20_greedy/solutions/ex08_greedy_vs_dp.py`

## 20.8 Huffman coding ○

Repeatedly merge the two lightest trees in a min-heap of `(weight, counter, tree)`: O(k log k).
Exchange: some optimal tree has the two rarest symbols as deepest siblings. Encoded length =
sum of merge weights; for a 5, b 9, c 12, d 13, e 16, f 45, ex09 prints 224 bits vs 300 fixed.
→ repo: `chapters/ch20_greedy/solutions/ex09_huffman.py`

## 20.9 Practice set

ex10 (order: README): arrows (§20.2), rooms (§15.8), boats (sort; pair
heaviest with lightest if they fit; O(n log n)).
Graphs: §16.10, §16.16. More: Ch. 45, 121–127.

## Interviewer's view

- State the rule *and* its proof sentence before coding.
- Volunteer the counterexample to the tempting rule (earliest start, largest coin).
- No proof in two minutes? Say so and switch to DP.

## Exercises

Index and stubs: `chapters/ch20_greedy/README.md`.

| Id | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | Activity selection / fewest removals | ★ | sort by end |
| ex02 | Jump Game I and II | ★ | furthest reach, BFS layers |
| ex03 | Gas station | ★ | restart after negative prefix |
| ex04 | Candy | ★ | two passes |
| ex05 | Partition labels | ★ | last occurrence |
| ex06 | Reorganise string | ◆ | max-heap + hold-out |
| ex07 | Task scheduler | ◆ | heap simulation, frame formula |
| ex08 | Greedy vs DP: coins, knapsack | ★ | counterexample search |
| ex09 | Huffman coding | ○ | merge two smallest |
| ex10 | Arrows, rooms, boats | ◆ | sort + sweep, two pointers |

## Checkpoint quiz

1. Why sort by end for activity selection? Give the exchange in one line.
2. In Jump Game II, what is `layer_end`, and why stop the loop at `len(nums) - 1`?
3. Why does candy need two passes?
4. Task scheduler: the answer for `AAAABBB`, n = 1?
5. Coins `[1, 3, 4]`: where does largest-first fail?

<details>
<summary>Answers</summary>

1. The earliest-ending meeting can replace the first one of any optimal schedule.
2. The furthest index reachable in `jumps` jumps. On the last index you are done; scanning
   it can open a spurious layer (an extra jump, or −1 when `nums[-1] == 0`).
3. One pass sees only left neighbours: `[5, 4, 3, 2, 1]` gets all 1s.
4. f = 4, m = 1: max(7, 3 · 2 + 1) = 7 (`ABABABA`).
5. Amount 6: 4+1+1 vs 3+3; use the DP of §19.6.

</details>

## Summary card

- Greedy = one safe choice + a smaller same problem. Prove it or find one counterexample.
- Intervals, arrows: sort by **end**; `>=` half-open, `>` closed. O(n log n).
- Jump game: furthest reach (I); BFS layers without a queue (II). O(n), O(1).
- Gas station: negative tank → restart at i + 1; total < 0 → −1. Candy: two passes, max.
  Partition labels: cut where `i` equals the furthest last occurrence.
- Heaps: most frequent, not just used; scheduler = max(N, (f − 1)(n + 1) + m).
- Non-canonical coins, 0/1 knapsack, weighted intervals → DP.
