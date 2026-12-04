"""
Exercise 11 — The "Know These" Sorts: Bubble, Selection, Insertion [Tier: ○ Reference]
Chapter 11 · Pattern: quadratic sorts · Target time: 15 min

Problem
-------
Implement bubble sort (with early exit), selection sort and insertion sort.
Each function returns (sorted_list, number_of_swaps_or_shifts) so you can
compare how much work each does on sorted, reversed and random input. Then
show which of the three are stable.

Examples
--------
>>> solve([5, 2, 4, 6, 1, 3])
[1, 2, 3, 4, 5, 6]

Constraints
-----------
- Only for small n. These are O(n^2).

Hints
-----
- Bubble: after pass t the t largest items are in place; stop if no swap happened.
- Selection: find the minimum of a[i:], swap it into a[i].
- Insertion: hold a[i], shift bigger items right, drop it into the gap.
- Count swaps / shifts to compare the work on sorted vs reversed input.

Wrong-but-tempting
------------------
- Bubble or insertion sort with `>=` instead of `>`: still sorted, but equal
  keys are swapped past each other, so the sort is no longer stable.
- Bubble sort without the `swapped` flag: correct, but loses the O(n) best case.
- Calling selection sort "stable" because it does few swaps: the long jump
  of each swap can move an item past an equal one (see the Card demo).

Follow-ups
----------
- Which would you use for 10 elements? Insertion sort (low overhead).
- Which minimises writes? Selection sort.
- Which works on a stream as items arrive? Insertion sort.
"""
from __future__ import annotations


def bubble_sort(nums: list) -> tuple[list, int]:
    raise NotImplementedError("TODO")


def selection_sort(nums: list) -> tuple[list, int]:
    raise NotImplementedError("TODO")


def insertion_sort(nums: list) -> tuple[list, int]:
    raise NotImplementedError("TODO")


def solve(nums: list) -> list:
    raise NotImplementedError("TODO")


class Card:
    """Compares by rank only, so we can watch what happens to equal ranks."""

    def __init__(self, rank: int, suit: str) -> None:
        self.rank, self.suit = rank, suit

    def __lt__(self, other: "Card") -> bool:
        return self.rank < other.rank

    def __gt__(self, other: "Card") -> bool:
        return self.rank > other.rank

    def __repr__(self) -> str:
        return f"{self.rank}{self.suit}"


def main() -> None:
    inputs = {"sorted": [1, 2, 3, 4, 5, 6], "reversed": [6, 5, 4, 3, 2, 1],
              "random": [5, 2, 4, 6, 1, 3]}
    print(f"{'input':<9} {'bubble swaps':>12} {'selection swaps':>15} {'insertion shifts':>16}")
    for name, arr in inputs.items():
        print(f"{name:<9} {bubble_sort(arr)[1]:>12} {selection_sort(arr)[1]:>15} "
              f"{insertion_sort(arr)[1]:>16}")
    arr = [5, 2, 4, 6, 1, 3]
    print("all agree:", bubble_sort(arr)[0] == selection_sort(arr)[0] == solve(arr) == sorted(arr))
    cards = [Card(2, "a"), Card(2, "b"), Card(1, "c")]
    print("input cards :", cards)
    print("bubble      :", bubble_sort(cards)[0])
    print("selection   :", selection_sort(cards)[0], "<- 2a and 2b swapped: not stable")
    print("insertion   :", insertion_sort(cards)[0])
    print("edge cases:", solve([]), solve([1]), solve([2, 2, 1]))


if __name__ == "__main__":
    main()
