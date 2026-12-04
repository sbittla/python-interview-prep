"""
Exercise 065 — Best Worst-Case for Every Window Size                [Tier: ◆ Extended]
Chapter 45 · Stacks and queues · Advanced · Pattern: Monotonic stack spans + suffix maximum · Target time: 30 min

Problem
-------
For a list of n integers and each window size w = 1..n, look at every contiguous window of
length w, take the minimum of each window, and keep the largest of those minimums.
Return the n answers as a list (index 0 is for w = 1).
(Resembles the "maximum of minimums for every window size" problem.)
See also: Chapter 12 ex09 (sliding-window maximum for one fixed size) and ex07
(previous/next smaller element spans).

Examples
--------
>>> solve([10, 20, 30, 50, 10, 70, 30])
[70, 30, 20, 10, 10, 10, 10]
>>> solve([1, 2, 3])
[3, 2, 1]
>>> solve([])
[]

Constraints
-----------
- 0 <= n <= 10^5
- -10^9 <= nums[i] <= 10^9

Hidden edge cases
-----------------
- Equal values: a run of equal values spans the whole run, whichever tie rule you use.
- Some window sizes are the exact span of no element: they inherit the answer of a larger
  size (the answers never increase as w grows).
- A strictly increasing list: the answer for size w is nums[n - w].
- Single element or empty list.

Hints
-----
1. Turn the question around: for each element, what is the longest window in which it is
   the minimum? That length is (next smaller index) - (previous smaller index) - 1.
2. An element that is the minimum of a window of length L is also a candidate for every
   smaller size (any shorter window inside that span has a minimum >= it).
3. Record each element at its span length, then sweep from large w to small w taking a
   running maximum.

Approach ladder
---------------
1. Brute force — for every start, extend the end with a running minimum and update the
   answer for that length. O(n^2) time, O(n) space.
2. Improved — for each size w, run the sliding-window minimum with a monotonic deque
   (Chapter 12 ex09 mirrored). O(n) per size, O(n^2) overall: no asymptotic gain, but a
   natural thing to try first.
3. Optimal — one monotonic-stack pass gives every element's span; ans[span] =
   max(ans[span], value); then ans[w] = max(ans[w], ans[w + 1]) from the right.
   O(n) time, O(n) space. We move up because every window size is answered by the n
   spans at once.

Complexity
----------
Optimal: O(n) time, O(n) space.

Follow-ups
----------
- Minimum of maximums for every window size (flip the comparisons).
- Answer only q queried sizes (the same table, then O(1) per query).
- Largest rectangle in a histogram: maximise value * span instead of tabulating spans.

Common wrong answers
--------------------
- Skipping the suffix-maximum sweep, leaving sizes that no span hits at the default value.
- Off-by-one in the span: it is next - prev - 1, not next - prev.
- Strict comparisons on both sides of a run of equal values, which shortens the span.
"""
from __future__ import annotations

from collections import deque


def brute_force(nums: list[int]) -> list[int]:
    """Every window via a running minimum. O(n^2)."""
    n = len(nums)
    best = [None] * n
    for i in range(n):
        lo = nums[i]
        for j in range(i, n):
            lo = min(lo, nums[j])
            w = j - i
            if best[w] is None or lo > best[w]:
                best[w] = lo
    return best


def per_size_deque(nums: list[int]) -> list[int]:
    """Sliding-window minimum for each size separately. O(n^2)."""
    n = len(nums)
    out = []
    for w in range(1, n + 1):
        dq: deque[int] = deque()            # indices with increasing values
        best = None
        for i, x in enumerate(nums):
            while dq and nums[dq[-1]] >= x:
                dq.pop()
            dq.append(i)
            if dq[0] <= i - w:
                dq.popleft()
            if i >= w - 1:
                lo = nums[dq[0]]
                best = lo if best is None else max(best, lo)
        out.append(best)
    return out


def solve(nums: list[int]) -> list[int]:
    """Span of each element as the minimum, then a suffix maximum over sizes."""
    n = len(nums)
    if n == 0:
        return []
    prev = [-1] * n                          # previous strictly smaller index
    nxt = [n] * n                            # next smaller-or-equal index
    stack: list[int] = []
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] >= x:
            nxt[stack.pop()] = i
        prev[i] = stack[-1] if stack else -1
        stack.append(i)
    best = [None] * (n + 2)                  # best[length]
    for i, x in enumerate(nums):
        span = nxt[i] - prev[i] - 1
        if best[span] is None or x > best[span]:
            best[span] = x
    for w in range(n - 1, 0, -1):            # a span-L minimum also works for every w < L
        if best[w + 1] is not None and (best[w] is None or best[w + 1] > best[w]):
            best[w] = best[w + 1]
    return best[1:n + 1]


# Minimal interview version
def minimal(nums):
    n = len(nums)
    left, right, st = [-1] * n, [n] * n, []
    for i, x in enumerate(nums):
        while st and nums[st[-1]] >= x:
            right[st.pop()] = i
        left[i] = st[-1] if st else -1
        st.append(i)
    ans = [float("-inf")] * (n + 2)
    for i, x in enumerate(nums):
        L = right[i] - left[i] - 1
        ans[L] = max(ans[L], x)
    for w in range(n - 1, 0, -1):
        ans[w] = max(ans[w], ans[w + 1])
    return ans[1:n + 1]


def main() -> None:
    for nums in ([10, 20, 30, 50, 10, 70, 30], [1, 2, 3], [3, 2, 1], [], [5],
                 [4, 4, 4], [2, -1, 3, -1, 5]):
        print(f"{nums} -> {solve(nums)}")
    big = [(i * 7919) % 100_003 for i in range(100_000)]
    res = solve(big)
    print(f"100000 values: sizes 1..3 -> {res[:3]}, size 100000 -> {res[-1]}, "
          f"non-increasing: {all(a >= b for a, b in zip(res, res[1:]))}")
    print(f"minimal: {minimal([10, 20, 30, 50, 10, 70, 30])}")


if __name__ == "__main__":
    main()
