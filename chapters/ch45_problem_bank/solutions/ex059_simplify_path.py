"""
Exercise 059 — Canonical Form of a Unix Path                [Tier: ★ Core]
Chapter 45 · Stacks and queues · Beginner · Pattern: Split + stack of components · Target time: 12 min

Problem
-------
You get an absolute Unix-style path (it starts with '/'). Return its canonical form:
- it starts with exactly one '/', and components are separated by exactly one '/';
- '.' (current directory) components disappear;
- '..' removes the previous component; at the root it does nothing;
- any other name, including '...' or '.hidden', is an ordinary directory name;
- no trailing '/' unless the answer is the root "/".
(Resembles the well-known "Simplify Path" problem.)

Examples
--------
>>> solve("/home//user/./docs/../")
'/home/user'
>>> solve("/../")
'/'
>>> solve("/a/.../b/..")
'/a/...'

Constraints
-----------
- 1 <= len(path) <= 3000
- path[0] == '/'
- Characters are letters, digits, '.', '_' and '/'.

Hidden edge cases
-----------------
- Repeated slashes, including a leading "//" (POSIX lets `posixpath.normpath` keep it!).
- '..' above the root.
- Names made only of dots: '...' is a real directory.
- Everything cancels, so the answer is "/".

Hints
-----
1. Split on '/'. Empty pieces come from repeated slashes and can be ignored.
2. A directory name goes onto a stack; '..' pops it.

Approach ladder
---------------
1. Library — `posixpath.normpath` does almost all of it in O(n), but it keeps a leading
   "//" (POSIX says that may mean something special) and the interviewer wants the logic,
   not the call. Useful as a cross-check once the "//" case is patched.
2. Optimal — split on '/', walk the pieces with a stack (skip '' and '.', pop on '..',
   push anything else), then join. O(n) time, O(n) space. This is the expected answer.

Complexity
----------
Optimal: O(n) time, O(n) space.

Follow-ups
----------
- Relative paths: '..' at the start must be kept, not dropped.
- Resolve a relative path against a current working directory (`cd` simulator).
- Symbolic links: why can't '..' be resolved purely textually any more?

Common wrong answers
--------------------
- Treating '...' as "go up two levels".
- Popping from an empty stack on '/..'.
- Returning "" instead of "/" when everything cancels.
"""
from __future__ import annotations

import posixpath


def brute_force(path: str) -> str:
    """Standard library, patched for the leading '//' that POSIX preserves."""
    return "/" + posixpath.normpath(path).lstrip("/")


def solve(path: str) -> str:
    """Stack of directory names."""
    stack: list[str] = []
    for part in path.split("/"):
        if part == "..":
            if stack:
                stack.pop()
        elif part and part != ".":
            stack.append(part)
    return "/" + "/".join(stack)


# Minimal interview version
def minimal(path):
    st = []
    for p in path.split("/"):
        if p == ".." and st:
            st.pop()
        elif p not in ("", ".", ".."):
            st.append(p)
    return "/" + "/".join(st)


def main() -> None:
    for p in ("/home//user/./docs/../", "/../", "/a/.../b/..", "//a//b/", "/a/./b/../../c/",
              "/.", "/.hidden/x/.."):
        print(f"{p!r:>26} -> {solve(p)!r}")
    print(f"normpath keeps '//': {posixpath.normpath('//a')!r}; patched: {brute_force('//a')!r}")
    print(f"minimal: {minimal('/x/y/../../..')!r}")


if __name__ == "__main__":
    main()
