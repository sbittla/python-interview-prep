"""
Exercise 124 — Fewest Clips to Cover a Recording               [Tier: ◆ Extended]
Chapter 45 · Greedy and intervals · Intermediate · Pattern: Greedy furthest reach (jump-game on intervals) · Target time: 20 min

Problem
-------
A recording spans time [0, T]. You have video clips, each clips[i] = [start, end], that
may overlap and may extend past T. Pick the fewest clips whose union covers all of
[0, T] (clips can be trimmed). Return that number, or -1 if coverage is impossible.
(Resembles the well-known "Video Stitching" problem.)

Examples
--------
>>> solve([[0, 2], [4, 6], [8, 10], [1, 9], [1, 5], [5, 9]], 10)
3
>>> solve([[0, 1], [1, 2]], 5)
-1
>>> solve([[0, 4], [2, 8]], 5)
2

Constraints
-----------
- 0 <= len(clips) <= 10^4
- 0 <= start <= end <= 10^9, 0 <= T <= 10^9

Hidden edge cases
-----------------
- T == 0: zero clips are needed.
- No clip starts at 0: -1.
- A gap in the middle ([0, 3] and [4, 9]): -1 even though the ends look fine.
- Zero-length clips [5, 5] never help.

Hints
-----
1. While covering [0, reach], the next clip you pick must start at or before reach.
2. Among those, the only thing that matters is how far it reaches.
3. This is "jump game II" in disguise. See also Chapter 20 ex02.

Approach ladder
---------------
1. DP — best[t] = fewest clips covering [0, t]; for each clip, best[e'] = min over
   start <= t' of best[t'] + 1. O(T * n) time, O(T) space. Fine for small T; it is our
   referee.
2. Optimal — sort by start; sweep in rounds: among clips starting <= reach, take the
   furthest end as next_reach; if it does not grow, return -1. O(n log n) time,
   O(1) extra space. We move up because the answer does not depend on T's size.

Complexity
----------
Optimal: O(n log n) time for the sort, O(1) extra space.

Follow-ups
----------
- Return the chosen clips (record the argmax in each round).
- Weighted clips (minimise total cost): DP / shortest path over time points.
- Circular recording: try each starting clip or double the timeline.

Common wrong answers
--------------------
- Picking the longest clip first (does not minimise count; may leave gaps).
- Forgetting the "no progress" check, which loops forever or returns a wrong count.
- Off-by-one with touching clips: [0, 2] and [2, 4] do cover [0, 4].
"""
from __future__ import annotations


def brute_force(clips: list[list[int]], T: int) -> int:
    """DP over integer time points: best[t] = fewest clips covering [0, t]."""
    inf = float("inf")
    best = [0] + [inf] * T
    for t in range(1, T + 1):
        for s, e in clips:
            if s < t <= e:
                best[t] = min(best[t], best[s] + 1)
    return -1 if best[T] == inf else int(best[T])


def solve(clips: list[list[int]], T: int) -> int:
    """Sort by start, then extend coverage greedily one clip per round."""
    clips = sorted(clips)
    count = 0
    reach = 0
    i = 0
    while reach < T:
        furthest = reach
        while i < len(clips) and clips[i][0] <= reach:
            furthest = max(furthest, clips[i][1])
            i += 1
        if furthest == reach:
            return -1
        reach = furthest
        count += 1
    return count


# Minimal interview version
def minimal(clips, T):
    far = [0] * (T + 1)          # far[s] = furthest end of a clip starting at s
    for s, e in clips:
        if s <= T:
            far[s] = max(far[s], e)
    count = reach = nxt = 0
    for t in range(T):
        nxt = max(nxt, far[t])
        if t == reach:
            if nxt <= t:
                return -1
            count, reach = count + 1, nxt
    return count


def main() -> None:
    cases = [
        ([[0, 2], [4, 6], [8, 10], [1, 9], [1, 5], [5, 9]], 10),
        ([[0, 1], [1, 2]], 5),
        ([[0, 4], [2, 8]], 5),
        ([[1, 3]], 0),
        ([[0, 3], [4, 9]], 9),
        ([[0, 2], [2, 4], [4, 6]], 6),
    ]
    for clips, T in cases:
        print(f"T={T} clips={clips} -> {solve(clips, T)}")
    clips, T = cases[0]
    print(f"brute force agrees: {brute_force(clips, T) == solve(clips, T)}")
    print(f"minimal version (array of reaches, needs small T): {minimal(clips, T)}")


if __name__ == "__main__":
    main()
