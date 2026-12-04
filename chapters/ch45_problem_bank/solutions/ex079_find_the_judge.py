"""
Exercise 079 — Find the Village Judge                      [Tier: ★ Core]
Chapter 45 · Graphs · Beginner · Pattern: In/out-degree counting · Target time: 10 min

Problem
-------
A village has `n` people labelled 1..n. Each pair `(a, b)` in `trust` means person `a`
trusts person `b` (a directed edge a -> b). The village judge, if one exists, is the
single person who trusts nobody and is trusted by every other person. Return the
judge's label, or -1 if there is no judge. (Resembles the well-known "Find the Town
Judge" problem.)

Examples
--------
>>> solve(2, [(1, 2)])
2
>>> solve(3, [(1, 3), (2, 3), (3, 1)])
-1
>>> solve(1, [])
1

Constraints
-----------
- 1 <= n <= 10^5
- 0 <= len(trust) <= 2 * 10^5
- 1 <= a, b <= n and a != b; pairs are distinct.

Hidden edge cases
-----------------
- n == 1 with no edges: the lone person trusts nobody and "everyone else" is empty,
  so they are the judge.
- n == 2 with no edges: nobody is trusted by the other, so there is no judge.
- A candidate trusted by everyone who also trusts someone is NOT the judge.

Hints
-----
1. In graph terms the judge has in-degree n - 1 and out-degree 0.
2. You only ever need the difference in-degree minus out-degree for each person.

Approach ladder
---------------
1. Brute force — for every person, scan the whole trust list to check both
   conditions. O(n * m) time, O(1) space. Too slow when n and m are both 10^5.
2. Two degree arrays — count in-degree and out-degree in one pass, then look for
   in == n - 1 and out == 0. O(n + m) time, O(n) space.
3. Optimal — one net score array: +1 when trusted, -1 when trusting. Only the judge
   can reach n - 1, because reaching it needs every possible incoming edge and no
   outgoing one. O(n + m) time, O(n) space, one array instead of two.

Complexity
----------
Optimal: O(n + m) time, O(n) extra space.

Follow-ups
----------
- Trust arrives as a stream: keep the score array and a count of people at n - 1.
- The "celebrity" variant: you may only call knows(a, b); find the celebrity with
  O(n) calls using elimination.
- Return every person trusted by at least k others who trust nobody.

Common wrong answers
--------------------
- Checking only in-degree == n - 1 and forgetting the "trusts nobody" rule.
- Returning the first person with in-degree n - 1 when n == 1 is mishandled (returning
  -1 for a single-person village).
- Using 0-based indexing for 1-based labels and returning an off-by-one label.
"""
from __future__ import annotations


def brute_force(n: int, trust: list[tuple[int, int]]) -> int:
    """Check every person against the full edge list."""
    for person in range(1, n + 1):
        trusts_someone = any(a == person for a, _ in trust)
        trusted_by = sum(1 for _, b in trust if b == person)
        if not trusts_someone and trusted_by == n - 1:
            return person
    return -1


def two_arrays(n: int, trust: list[tuple[int, int]]) -> int:
    """Separate in-degree and out-degree counts."""
    indeg = [0] * (n + 1)
    outdeg = [0] * (n + 1)
    for a, b in trust:
        outdeg[a] += 1
        indeg[b] += 1
    for person in range(1, n + 1):
        if indeg[person] == n - 1 and outdeg[person] == 0:
            return person
    return -1


def solve(n: int, trust: list[tuple[int, int]]) -> int:
    """Net score: +1 for each incoming edge, -1 for each outgoing edge."""
    score = [0] * (n + 1)
    for a, b in trust:
        score[a] -= 1
        score[b] += 1
    for person in range(1, n + 1):
        if score[person] == n - 1:
            return person
    return -1


# Minimal interview version
def minimal(n, trust):
    s = [0] * (n + 1)
    for a, b in trust:
        s[a] -= 1
        s[b] += 1
    return next((p for p in range(1, n + 1) if s[p] == n - 1), -1)


def main() -> None:
    cases = [
        (2, [(1, 2)]),
        (3, [(1, 3), (2, 3)]),
        (3, [(1, 3), (2, 3), (3, 1)]),
        (1, []),
        (2, []),
        (4, [(1, 3), (1, 4), (2, 3), (2, 4), (4, 3)]),
    ]
    for n, trust in cases:
        print(f"n={n} trust={trust} -> judge {solve(n, trust)}")
    big = 100_000
    star = [(p, 1) for p in range(2, big + 1)]
    print(f"star of {big} people -> judge {solve(big, star)}")
    print(f"brute force agrees: {all(brute_force(n, t) == solve(n, t) for n, t in cases)}")
    print(f"minimal: {minimal(3, [(1, 3), (2, 3)])}")


if __name__ == "__main__":
    main()
