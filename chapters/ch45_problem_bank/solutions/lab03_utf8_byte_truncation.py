"""
AI Lab 03 — UTF-8 Safe Truncation to a Byte Budget         [Tier: ★ Core]
Chapter 45 · AI lab · Intermediate · Theme: tokenisation · Target time: 15 min

Problem
-------
A vector store limits metadata fields to `max_bytes` bytes of UTF-8, and byte-level
tokenizers see bytes, not characters. Write `solve(text, max_bytes, suffix="")` that returns
the longest prefix of `text` whose UTF-8 encoding fits in `max_bytes`, **without cutting a
character in half**.

If the text has to be cut and a `suffix` (such as "…") is given, the result is
prefix + suffix and the *whole* result must fit in `max_bytes`. If even the suffix does not
fit, return "". When the text already fits, return it unchanged (no suffix).

Examples
--------
>>> solve("héllo", 3)
'hé'
>>> solve("日本語", 7)
'日本'
>>> solve("hello world", 8, suffix="…")   # "…" is 3 bytes, leaving 5 for text
'hello…'
>>> solve("hi", 2, suffix="…")
'hi'

Constraints
-----------
- 0 <= len(text) <= 10^6; `max_bytes` >= 0 (negative -> ValueError).
- Characters take 1-4 bytes in UTF-8 (ASCII 1, "é" 2, "日" 3, emoji 4).

Hidden edge cases
-----------------
- `max_bytes = 0` -> "".
- A budget that ends inside a 4-byte emoji must drop the whole emoji.
- Suffix longer than the budget -> "" (never a partial suffix).
- Exactly-fitting text keeps all characters and gets no suffix.

Hints
-----
1. UTF-8 continuation bytes all look like 0b10xxxxxx.
2. Encode once, cut at `max_bytes`, then step back while the byte at the cut is a
   continuation byte.

Approach ladder
---------------
1. Brute force — try prefixes from longest to shortest and encode each one until it fits.
   O(n^2) time. Obviously correct, quadratic on long texts.
2. Per-character sum — add `len(ch.encode())` per character until the budget is hit.
   O(n) time, but a Python-level loop over every character.
3. Optimal — encode once, back off at most 3 bytes over continuation bytes, decode the
   prefix. O(n) for the encode, O(1) for the boundary search. We move up because the
   boundary check needs no per-character work.

Complexity
----------
Optimal: O(n) time (one encode/decode), O(n) space for the bytes.

Follow-ups
----------
- Do not split a grapheme cluster (letter + combining accent, emoji ZWJ sequences).
- Truncate in the middle ("start…end") instead of at the end.
- Truncate to a token budget using a tokenizer's offsets (lab 01).

Common wrong answers
--------------------
- `text[:max_bytes]`: counts characters, not bytes, so "日本語"[:7] is 9 bytes.
- `text.encode()[:max_bytes].decode()` raises UnicodeDecodeError on a split character.
- Appending the suffix without reserving room for it, so the result is over budget.
"""
from __future__ import annotations


def _check(max_bytes: int) -> None:
    if max_bytes < 0:
        raise ValueError("max_bytes must be >= 0")


def brute_force(text: str, max_bytes: int, suffix: str = "") -> str:
    """Try every prefix from the longest down (O(n^2))."""
    _check(max_bytes)
    if len(text.encode("utf-8")) <= max_bytes:
        return text
    budget = max_bytes - len(suffix.encode("utf-8"))
    if budget < 0:
        return ""
    for end in range(len(text), -1, -1):
        if len(text[:end].encode("utf-8")) <= budget:
            return text[:end] + suffix
    return suffix  # unreachable: the empty prefix always fits


def per_char(text: str, max_bytes: int, suffix: str = "") -> str:
    """Running byte count per character (O(n), Python loop)."""
    _check(max_bytes)
    if len(text.encode("utf-8")) <= max_bytes:
        return text
    budget = max_bytes - len(suffix.encode("utf-8"))
    if budget < 0:
        return ""
    used = 0
    for i, ch in enumerate(text):
        used += len(ch.encode("utf-8"))
        if used > budget:
            return text[:i] + suffix
    return text + suffix


def solve(text: str, max_bytes: int, suffix: str = "") -> str:
    """Encode once, step back over continuation bytes (0b10xxxxxx)."""
    _check(max_bytes)
    data = text.encode("utf-8")
    if len(data) <= max_bytes:
        return text
    budget = max_bytes - len(suffix.encode("utf-8"))
    if budget < 0:
        return ""
    cut = budget
    while cut > 0 and (data[cut] & 0xC0) == 0x80:  # data[cut] is the first byte we drop
        cut -= 1
    return data[:cut].decode("utf-8") + suffix


# Minimal interview version
def minimal(text, max_bytes, suffix=""):
    if max_bytes < 0:
        raise ValueError("negative budget")
    b, s = text.encode(), suffix.encode()
    if len(b) <= max_bytes:
        return text
    if len(s) > max_bytes:
        return ""
    return b[: max_bytes - len(s)].decode("utf-8", "ignore") + suffix


def main() -> None:
    cases = [("héllo", 3, ""), ("日本語", 7, ""), ("hello world", 8, "…"), ("hi", 2, "…"),
             ("ok 👍 done", 6, ""), ("ok 👍 done", 7, ""), ("abc", 0, ""), ("abcdef", 2, "…"),
             ("", 5, "…")]
    for text, n, suffix in cases:
        out = solve(text, n, suffix)
        print(f"{text!r:16} max={n} suffix={suffix!r:4} -> {out!r} ({len(out.encode())} bytes)")
    try:
        solve("x", -1)
    except ValueError as e:
        print(f"max_bytes=-1 -> ValueError: {e}")
    sample = "naïve 日本 👍🏽 café"
    agree = all(solve(sample, n, s) == brute_force(sample, n, s) == per_char(sample, n, s)
                == minimal(sample, n, s) for n in range(30) for s in ("", "…"))
    print(f"all rungs agree on every budget 0..29: {agree}")


if __name__ == "__main__":
    main()
