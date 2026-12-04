"""
AI Lab 04 — Pad a Batch: Attention Mask and Position Ids   [Tier: ◆ Extended]
Chapter 45 · AI lab · Intermediate · Theme: tokenisation · Target time: 20 min

Problem
-------
Token id sequences of different lengths must become one rectangular array before a model
can run on them. Write

    solve(seqs, pad_id=0, max_len=None, side="right", truncate="right") -> dict

returning three int64 numpy arrays of shape (batch, L):
- "input_ids": the sequences, padded with `pad_id`;
- "attention_mask": 1 on real tokens, 0 on padding;
- "position_ids": 0, 1, 2, ... counted over the *real* tokens only; padding gets 0.

L = the longest sequence length, capped at `max_len` if given. Sequences longer than L
are cut: `truncate="right"` keeps the first L tokens, `"left"` keeps the last L (what chat
models do to keep the most recent turns). `side` says where the padding goes; decoder-only
models generate with **left** padding so every row's last column is a real token.

See also: Chapter 39 ex03 (causal and padding masks inside attention).

Examples
--------
>>> b = solve([[5, 6, 7], [8]], side="left")
>>> b["input_ids"].tolist(), b["attention_mask"].tolist(), b["position_ids"].tolist()
([[5, 6, 7], [0, 0, 8]], [[1, 1, 1], [0, 0, 1]], [[0, 1, 2], [0, 0, 0]])
>>> solve([[1, 2, 3, 4]], max_len=2, truncate="left")["input_ids"].tolist()
[[3, 4]]

Constraints
-----------
- 0 <= batch <= 10^4, sequence lengths <= 10^4; `side` and `truncate` in {"left", "right"}
  (anything else -> ValueError); `max_len` >= 0 when given.

Hidden edge cases
-----------------
- Empty batch -> arrays of shape (0, 0).
- A batch of only empty sequences -> shape (batch, 0).
- `max_len=0` -> shape (batch, 0).
- With left padding the first real token must get position 0, not the number of pads
  (a classic bug that shifts every positional embedding).
- `pad_id` may also appear as a real token; the mask, not the id, says what is padding.

Hints
-----
1. Allocate the full arrays first (`np.full`, `np.zeros`), then copy each row into a slice.
2. With left padding a row of length n occupies columns L-n .. L-1.

Approach ladder
---------------
1. Brute force — build Python lists of lists row by row (pad, mask, positions), then
   `np.array`. O(B * L) time with Python-level work per element.
2. Optimal — preallocate and write each row with one slice assignment per array.
   O(B * L) memory writes but only O(B) Python operations. We move up because the
   per-element Python loop dominates for long sequences.

Complexity
----------
Optimal: O(B * L) time and space for the outputs, O(B) Python-level steps.

Follow-ups
----------
- Sort by length into buckets so batches waste less padding.
- Pack several short sequences into one row with a block-diagonal attention mask.
- Build the 4-D additive mask (0 / -inf) that attention actually consumes.

Common wrong answers
--------------------
- Deriving the mask from `ids != pad_id` (breaks when pad_id is a real token).
- Positions 0..L-1 for every row regardless of padding.
- Truncating from the wrong end for chat history.
"""
from __future__ import annotations

import numpy as np


def _check(side: str, truncate: str, max_len: int | None) -> None:
    if side not in ("left", "right") or truncate not in ("left", "right"):
        raise ValueError("side and truncate must be 'left' or 'right'")
    if max_len is not None and max_len < 0:
        raise ValueError("max_len must be >= 0")


def _cut(seq: list[int], length: int, truncate: str) -> list[int]:
    if len(seq) <= length:
        return list(seq)
    return list(seq[:length]) if truncate == "right" else list(seq[len(seq) - length:])


def _width(seqs: list[list[int]], max_len: int | None) -> int:
    longest = max((len(s) for s in seqs), default=0)
    return longest if max_len is None else min(longest, max_len)


def brute_force(seqs, pad_id=0, max_len=None, side="right", truncate="right"):
    """Python lists row by row, converted at the end."""
    _check(side, truncate, max_len)
    width = _width(seqs, max_len)
    ids, mask, pos = [], [], []
    for seq in seqs:
        row = _cut(seq, width, truncate)
        pad = width - len(row)
        real_pos = list(range(len(row)))
        if side == "right":
            ids.append(row + [pad_id] * pad)
            mask.append([1] * len(row) + [0] * pad)
            pos.append(real_pos + [0] * pad)
        else:
            ids.append([pad_id] * pad + row)
            mask.append([0] * pad + [1] * len(row))
            pos.append([0] * pad + real_pos)
    shape = (len(seqs), width)
    return {k: np.array(v, dtype=np.int64).reshape(shape)
            for k, v in (("input_ids", ids), ("attention_mask", mask), ("position_ids", pos))}


def solve(seqs, pad_id=0, max_len=None, side="right", truncate="right"):
    """Preallocate, then one slice assignment per row and array."""
    _check(side, truncate, max_len)
    width = _width(seqs, max_len)
    ids = np.full((len(seqs), width), pad_id, dtype=np.int64)
    mask = np.zeros((len(seqs), width), dtype=np.int64)
    pos = np.zeros((len(seqs), width), dtype=np.int64)
    for r, seq in enumerate(seqs):
        row = _cut(seq, width, truncate)
        n = len(row)
        cols = slice(0, n) if side == "right" else slice(width - n, width)
        ids[r, cols] = row
        mask[r, cols] = 1
        pos[r, cols] = np.arange(n)
    return {"input_ids": ids, "attention_mask": mask, "position_ids": pos}


# Minimal interview version
def minimal(seqs, pad_id=0, max_len=None, side="right", truncate="right"):
    _check(side, truncate, max_len)
    w = _width(seqs, max_len)
    ids = np.full((len(seqs), w), pad_id, dtype=np.int64)
    mask = np.zeros_like(ids)
    for r, s in enumerate(seqs):
        s = s[:w] if truncate == "right" else s[max(0, len(s) - w):]
        if s:
            if side == "right":
                ids[r, :len(s)], mask[r, :len(s)] = s, 1
            else:
                ids[r, w - len(s):], mask[r, w - len(s):] = s, 1
    pos = np.maximum(np.cumsum(mask, axis=1) - 1, 0) * mask
    return {"input_ids": ids, "attention_mask": mask, "position_ids": pos}


def _show(title: str, batch: dict) -> None:
    print(title)
    for key in ("input_ids", "attention_mask", "position_ids"):
        print(f"  {key:15} {batch[key].tolist()}")


def main() -> None:
    seqs = [[5, 6, 7], [8], [0, 9]]
    _show("right padding:", solve(seqs))
    _show("left padding:", solve(seqs, side="left"))
    _show("max_len=2, truncate left, pad_id=-1:", solve([[1, 2, 3, 4], [5]], pad_id=-1, max_len=2, truncate="left"))
    print(f"empty batch shape: {solve([])['input_ids'].shape}")
    print(f"all-empty rows shape: {solve([[], []])['input_ids'].shape}")
    print(f"max_len=0 shape: {solve([[1, 2]], max_len=0)['input_ids'].shape}")
    try:
        solve(seqs, side="middle")
    except ValueError as e:
        print(f"side='middle' -> ValueError: {e}")
    same = all(np.array_equal(solve(seqs, side=s)[k], brute_force(seqs, side=s)[k])
               and np.array_equal(solve(seqs, side=s)[k], minimal(seqs, side=s)[k])
               for s in ("left", "right") for k in ("input_ids", "attention_mask", "position_ids"))
    print(f"brute force and minimal agree: {same}")


if __name__ == "__main__":
    main()
