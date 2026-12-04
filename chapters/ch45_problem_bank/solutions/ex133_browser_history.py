"""
Exercise 133 — Browser Back/Forward History                   [Tier: ★ Core]
Chapter 45 · Design-style problems · Intermediate · Pattern: Array + cursor with logical end · Target time: 15 min

Problem
-------
Design `BrowserHistory(homepage)` for a single tab:
- `visit(url)`: open url from the current page; all forward history is discarded.
- `back(steps)`: move back at most `steps` pages; return the current url.
- `forward(steps)`: move forward at most `steps` pages; return the current url.
`solve(ops, args)` replays an operation list (ops[0] is the constructor) and returns
each call's result, None for the constructor and for `visit`. (Resembles the
well-known "Design Browser History" problem.)

Examples
--------
>>> solve(["BrowserHistory", "visit", "visit", "back", "forward", "visit", "forward", "back"],
...       [["home"], ["a"], ["b"], [1], [1], ["c"], [5], [9]])
[None, None, None, 'a', 'b', None, 'c', 'home']

Constraints
-----------
- Up to 10^5 calls; 1 <= steps <= 10^5; urls are non-empty strings.

Hidden edge cases
-----------------
- back/forward further than possible clamp at the ends (they never raise).
- visit after going back must drop the old forward pages, even if they are still
  physically in the array.
- Visiting the same url as the current page still adds an entry.

Hints
-----
1. A list of pages plus an index of the current page is enough.
2. Instead of slicing off the forward pages on every visit, remember where the valid
   history ends and overwrite in place.

Approach ladder
---------------
1. Two stacks — back stack and forward stack; back(k) pops up to k items one at a time.
   O(steps) per back/forward, O(1) visit (clear the forward stack is O(k) though).
2. List + slice — `pages = pages[:cur + 1] + [url]`. O(1) back/forward, but O(n) visit.
3. Optimal — list + cursor + logical end: visit writes at cur + 1 (append or overwrite)
   and sets end = cur + 1. O(1) amortised for every call, O(n) space. We move up
   because no call ever copies or walks the history.

Complexity
----------
Optimal: O(1) amortised per call, O(number of visits) space.

Follow-ups
----------
- Multiple tabs sharing a global "recently closed" list.
- Cap history at N entries (ring buffer with a moving start).
- Return the full back list for a UI menu (slice pages[:cur]).

Common wrong answers
--------------------
- Forgetting to discard forward history on visit.
- Clamping with `cur - steps` but not at 0 (negative indices wrap in Python!).
- Forward clamped to len(pages) - 1 instead of the logical end after an overwrite.
"""
from __future__ import annotations


def _replay(cls, ops: list[str], args: list[list]) -> list:
    """Construct with args[0], then call each later op; collect the return values."""
    obj = cls(*args[0])
    out: list = [None]
    for op, a in zip(ops[1:], args[1:]):
        out.append(getattr(obj, op)(*a))
    return out


class TwoStackHistory:
    """Brute force: back stack (with current on top) and forward stack."""

    def __init__(self, homepage: str) -> None:
        self.back_stack = [homepage]
        self.fwd_stack: list[str] = []

    def visit(self, url: str) -> None:
        self.back_stack.append(url)
        self.fwd_stack.clear()

    def back(self, steps: int) -> str:
        while steps and len(self.back_stack) > 1:
            self.fwd_stack.append(self.back_stack.pop())
            steps -= 1
        return self.back_stack[-1]

    def forward(self, steps: int) -> str:
        while steps and self.fwd_stack:
            self.back_stack.append(self.fwd_stack.pop())
            steps -= 1
        return self.back_stack[-1]


class BrowserHistory:
    """List of pages, cursor `cur`, and `end` = index of the last valid page."""

    def __init__(self, homepage: str) -> None:
        self.pages = [homepage]
        self.cur = 0
        self.end = 0

    def visit(self, url: str) -> None:
        self.cur += 1
        if self.cur == len(self.pages):
            self.pages.append(url)
        else:
            self.pages[self.cur] = url      # overwrite stale forward page
        self.end = self.cur

    def back(self, steps: int) -> str:
        self.cur = max(0, self.cur - steps)
        return self.pages[self.cur]

    def forward(self, steps: int) -> str:
        self.cur = min(self.end, self.cur + steps)
        return self.pages[self.cur]


def brute_force(ops: list[str], args: list[list]) -> list:
    return _replay(TwoStackHistory, ops, args)


def solve(ops: list[str], args: list[list]) -> list:
    return _replay(BrowserHistory, ops, args)


# Minimal interview version
def minimal(ops, args):
    class History:
        def __init__(self, home):
            self.p, self.i = [home], 0

        def visit(self, url):
            self.i += 1
            self.p[self.i:] = [url]

        def back(self, k):
            self.i = max(0, self.i - k)
            return self.p[self.i]

        def forward(self, k):
            self.i = min(len(self.p) - 1, self.i + k)
            return self.p[self.i]

    return _replay(History, ops, args)


def main() -> None:
    ops = ["BrowserHistory", "visit", "visit", "back", "forward", "visit", "forward", "back"]
    args = [["home"], ["a"], ["b"], [1], [1], ["c"], [5], [9]]
    print(f"example -> {solve(ops, args)}")
    ops2 = ["BrowserHistory", "visit", "visit", "visit", "back", "back", "visit", "forward", "back", "forward"]
    args2 = [["x"], ["y"], ["z"], ["w"], [2], [1], ["q"], [3], [1], [1]]
    print(f"overwrite after back -> {solve(ops2, args2)}")
    print(f"clamp at both ends -> {solve(['BrowserHistory', 'back', 'forward'], [['only'], [3], [3]])}")
    print(f"two-stack version agrees: {brute_force(ops2, args2) == solve(ops2, args2)}")
    print(f"minimal version: {minimal(ops2, args2)}")


if __name__ == "__main__":
    main()
