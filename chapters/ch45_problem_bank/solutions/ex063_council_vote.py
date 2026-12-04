"""
Exercise 063 — Two-Party Council: Who Wins the Banning Rounds?                [Tier: ◆ Extended]
Chapter 45 · Stacks and queues · Intermediate · Pattern: Two queues with re-enqueue (round-robin) · Target time: 20 min

Problem
-------
A council sits in a fixed order, given as a string of 'A' and 'B' (the two parties).
Voting goes round after round in seat order. When a member who has not been banned gets
their turn, they ban exactly one member of the other party who is still active. If, when
it is someone's turn, every active member belongs to their own party, that party wins.
Everybody plays optimally for their party. Return the winning party, "A" or "B".
(Resembles the well-known "Dota2 Senate" problem.)

Examples
--------
>>> solve("AB")
'A'
>>> solve("ABB")
'B'
>>> solve("BAAB")
'B'

Constraints
-----------
- 1 <= len(seats) <= 10^4
- seats contains only 'A' and 'B'.

Hidden edge cases
-----------------
- One party only ("AAA"): it wins immediately.
- The smaller party can win when its members act first ("BBAAA" -> "B").
- Bans carry across rounds: a member early in the next round can be banned by someone late
  in this round.

Hints
-----
1. The best move is to ban the opponent who would act soonest: they are the biggest threat.
2. Keep each party's seat numbers in a queue. Compare the two fronts: the one who acts
   first bans the other and goes to the back of its own queue for the next round.
   What seat number should it get there?

Approach ladder
---------------
1. Brute force — simulate seat by seat on a list of "active" flags; on each turn scan
   forward circularly for the next active opponent and ban them. O(n) per scan and n bans:
   O(n^2) time, O(n) space.
2. Optimal — two queues of seat indices. Pop both fronts; the smaller index acts first,
   bans the other, and is re-enqueued as index + n (its seat in the next round). Each ban
   costs O(1): O(n) time, O(n) space. We move up because the "next opponent" is always
   the front of the opponent's queue, so no scanning is needed.

Complexity
----------
Optimal: O(n) time (exactly one member is removed per comparison), O(n) space.

Follow-ups
----------
- Three parties: is "ban the next-acting opponent" still optimal? (Discuss whom to ban.)
- Return the full order of bans.
- Josephus problem: remove every k-th person in a circle (deque.rotate).

Common wrong answers
--------------------
- Counting members and declaring the majority the winner.
- Banning the first opponent in the string instead of the next one to act after you.
- Re-enqueuing with the same index, which breaks the round order.
"""
from __future__ import annotations

from collections import deque


def brute_force(seats: str) -> str:
    """Seat-by-seat simulation; scan circularly for the next active opponent."""
    n = len(seats)
    active = [True] * n
    i = 0
    while True:
        if active[i]:
            j = (i + 1) % n
            while j != i and not (active[j] and seats[j] != seats[i]):
                j = (j + 1) % n
            if j == i:                      # no active opponent left
                return seats[i]
            active[j] = False
        i = (i + 1) % n


def solve(seats: str) -> str:
    """Two queues of seat indices; the earlier one bans the other and goes round again."""
    n = len(seats)
    qa = deque(i for i, p in enumerate(seats) if p == "A")
    qb = deque(i for i, p in enumerate(seats) if p == "B")
    while qa and qb:
        a, b = qa.popleft(), qb.popleft()
        if a < b:
            qa.append(a + n)                # acts again next round
        else:
            qb.append(b + n)
    return "A" if qa else "B"


# Minimal interview version
def minimal(seats):
    n = len(seats)
    q = {p: deque(i for i, c in enumerate(seats) if c == p) for p in "AB"}
    while q["A"] and q["B"]:
        a, b = q["A"].popleft(), q["B"].popleft()
        winner, idx = ("A", a) if a < b else ("B", b)
        q[winner].append(idx + n)
    return "A" if q["A"] else "B"


def main() -> None:
    for seats in ("AB", "ABB", "BAAB", "AAA", "ABBAA", "BBAAA", "ABABAB", "AABBB"):
        print(f"{seats:>7} -> {solve(seats)}  (A seats {seats.count('A')}, B seats {seats.count('B')})")
    print(f"10000 seats alternating -> {solve('AB' * 5000)}")
    print(f"minimal: {minimal('BBBAAAAA')}")


if __name__ == "__main__":
    main()
