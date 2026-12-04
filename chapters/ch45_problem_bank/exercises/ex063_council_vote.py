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
    raise NotImplementedError("TODO")


def solve(seats: str) -> str:
    """Two queues of seat indices; the earlier one bans the other and goes round again."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(seats):
    raise NotImplementedError("TODO")


def main() -> None:
    for seats in ("AB", "ABB", "BAAB", "AAA", "ABBAA", "BBAAA", "ABABAB", "AABBB"):
        print(f"{seats:>7} -> {solve(seats)}  (A seats {seats.count('A')}, B seats {seats.count('B')})")
    print(f"10000 seats alternating -> {solve('AB' * 5000)}")
    print(f"minimal: {minimal('BBBAAAAA')}")


if __name__ == "__main__":
    main()
