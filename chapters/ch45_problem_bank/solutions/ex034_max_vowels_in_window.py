"""
Exercise 034 — Most Vowels in a Window of Length k           [Tier: ○ Reference]
Chapter 45 · Sliding window · Beginner · Pattern: Fixed-size window running count · Target time: 10 min

Problem
-------
Given a lowercase string `s` and an integer k with 1 <= k <= len(s), return the largest
number of vowels (a, e, i, o, u) found in any substring of length exactly k. Also
return the leftmost window achieving it. (Resembles the well-known "Maximum Number of
Vowels in a Substring of Given Length" problem.)

Examples
--------
>>> solve("abciiidef", 3)
3
>>> solve("leetcode", 3)
2
>>> best_window("rhythm", 2)
(0, 'rh')

Constraints
-----------
- 1 <= k <= len(s) <= 10^5
- `s` contains lowercase English letters only.

Hidden edge cases
-----------------
- No vowels at all: the answer is 0 and the leftmost window is s[:k].
- k == len(s): one window, the whole string.
- 'y' is not a vowel here.

Hints
-----
1. Neighbouring windows share k - 1 characters. What changes when you slide by one?
2. Add 1 if the entering character is a vowel; subtract 1 if the leaving one was.

Approach ladder
---------------
1. Brute force — count vowels in every window from scratch. O(n * k) time.
2. Prefix counts — vowels[i] = vowels in s[:i]; each window is one subtraction. O(n)
   time but O(n) extra space.
3. Optimal — running count updated as the window slides. O(n) time, O(1) space.
   We move up to drop the prefix array.

Complexity
----------
Optimal: O(n) time, O(1) extra space.

Follow-ups
----------
- Early exit: stop as soon as the count reaches k.
- Windows of length at most k, or "at least m vowels": becomes a variable-size window.

Common wrong answers
--------------------
- Initialising the best with 0 before counting the first window, then sliding from
  index 0 (double-counts the first character).
- Removing s[i - k + 1] instead of s[i - k] (off by one).
- Updating the leftmost best with >= instead of >, which returns the rightmost one.
"""
from __future__ import annotations

VOWELS = frozenset("aeiou")


def brute_force(s: str, k: int) -> int:
    return max(sum(ch in VOWELS for ch in s[i:i + k]) for i in range(len(s) - k + 1))


def prefix_counts(s: str, k: int) -> int:
    pre = [0]
    for ch in s:
        pre.append(pre[-1] + (ch in VOWELS))
    return max(pre[i + k] - pre[i] for i in range(len(s) - k + 1))


def best_window(s: str, k: int) -> tuple[int, str]:
    """(start, substring) of the leftmost window with the most vowels."""
    count = sum(ch in VOWELS for ch in s[:k])
    best, start = count, 0
    for i in range(k, len(s)):
        count += (s[i] in VOWELS) - (s[i - k] in VOWELS)
        if count > best:
            best, start = count, i - k + 1
    return start, s[start:start + k]


def solve(s: str, k: int) -> int:
    """Running count over a fixed window."""
    count = sum(ch in VOWELS for ch in s[:k])
    best = count
    for i in range(k, len(s)):
        count += (s[i] in VOWELS) - (s[i - k] in VOWELS)
        best = max(best, count)
    return best


# Minimal interview version
def minimal(s, k):
    v = [c in "aeiou" for c in s]
    cur = best = sum(v[:k])
    for i in range(k, len(s)):
        cur += v[i] - v[i - k]
        best = max(best, cur)
    return best


def main() -> None:
    for s, k in (("abciiidef", 3), ("leetcode", 3), ("rhythm", 2), ("aeiou", 2), ("bcdbcd", 6), ("a", 1)):
        print(f"{s!r} k={k}: most vowels={solve(s, k)} leftmost best window={best_window(s, k)}")
    sample = "programminginterviewsareaboutpatterns"
    print(f"brute force agrees: {all(brute_force(sample, k) == solve(sample, k) for k in range(1, 10))}")
    print(f"prefix counts agree: {all(prefix_counts(sample, k) == solve(sample, k) for k in range(1, 10))}")
    print(f"minimal version: {minimal(sample, 5)}")


if __name__ == "__main__":
    main()
