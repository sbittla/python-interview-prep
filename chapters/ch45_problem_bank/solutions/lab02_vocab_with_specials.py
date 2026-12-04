"""
AI Lab 02 — Vocabulary with Special Tokens and [UNK]        [Tier: ★ Core]
Chapter 45 · AI lab · Beginner · Theme: tokenisation · Target time: 15 min

Problem
-------
Build the vocabulary for a word-level model and the encode/decode pair around it.

`solve(corpus, min_freq=1, max_size=None)` returns a dict token -> id:
- Tokens are `line.lower().split()` over every line of `corpus`.
- The special tokens `SPECIALS = ("<pad>", "<unk>", "<bos>", "<eos>")` always get ids 0..3,
  in that order. A corpus word that equals a special token is not added twice.
- Then every word with count >= `min_freq`, ordered by count descending, ties broken
  alphabetically, gets the next id.
- `max_size` (if given) caps the *total* size including the specials; it must be >= 4.

`encode(text, vocab, add_bos_eos=True)` maps words to ids (unknown -> id of "<unk>") and
optionally wraps with <bos>/<eos>. `decode(ids, vocab, skip_specials=True)` joins tokens
with spaces, dropping specials when asked.

Examples
--------
>>> v = solve(["the cat sat", "the dog sat", "a cat"])
>>> [t for t, _ in sorted(v.items(), key=lambda kv: kv[1])]
['<pad>', '<unk>', '<bos>', '<eos>', 'cat', 'sat', 'the', 'a', 'dog']
>>> encode("The bird sat", v)
[2, 6, 1, 5, 3]
>>> decode([2, 6, 1, 5, 3], v)
'the <unk> sat'

Constraints
-----------
- Up to 10^5 lines, 10^6 words in total.
- Ids must be contiguous 0..len(vocab)-1 and deterministic (no set or dict-order luck).

Hidden edge cases
-----------------
- Empty corpus -> only the four specials.
- `max_size < 4` -> ValueError; `max_size == 4` -> specials only.
- `min_freq` larger than every count -> specials only.
- "<unk>" written literally in the corpus must not create a second id.
- `decode` keeps "<unk>" even with skip_specials=True (it carries information); it drops
  only <pad>, <bos>, <eos>.

Hints
-----
1. Count first, then sort the (word, count) pairs with a key of (-count, word).
2. Reserve the special ids before you assign any corpus id.

Approach ladder
---------------
1. Brute force — for each distinct word call `all_words.count(word)`. O(W * V) time.
   Fine for toy data, hopeless for a real corpus.
2. Optimal — one `Counter` pass, then one sort of the V distinct words.
   O(W + V log V) time, O(V) space. We move up because counting is a single pass.

Complexity
----------
Build: O(W + V log V) time, O(V) space. Encode/decode: O(length).

Follow-ups
----------
- Reserve extra ids for future special tokens without retraining.
- Replace rare words by subwords instead of <unk> (BPE, Chapter 38).
- Build the vocabulary in a streaming way when the corpus does not fit in memory.

Common wrong answers
--------------------
- Sorting by count only: ties come out in arbitrary order and ids change between runs.
- Applying `max_size` to corpus words only, so the vocabulary ends up 4 tokens too big.
- Dropping <unk> in decode, which hides how much text the model could not represent.
"""
from __future__ import annotations

from collections import Counter

SPECIALS = ("<pad>", "<unk>", "<bos>", "<eos>")
PAD, UNK, BOS, EOS = range(4)


def _check(max_size: int | None) -> None:
    if max_size is not None and max_size < len(SPECIALS):
        raise ValueError("max_size must be at least the number of special tokens")


def brute_force(corpus: list[str], min_freq: int = 1, max_size: int | None = None) -> dict[str, int]:
    """Count with list.count per distinct word (O(W * V))."""
    _check(max_size)
    words = [w for line in corpus for w in line.lower().split()]
    distinct = sorted(set(words) - set(SPECIALS))
    pairs = [(w, words.count(w)) for w in distinct]
    pairs = [p for p in pairs if p[1] >= min_freq]
    pairs.sort(key=lambda p: (-p[1], p[0]))
    vocab = {t: i for i, t in enumerate(SPECIALS)}
    for w, _ in pairs:
        if max_size is not None and len(vocab) >= max_size:
            break
        vocab[w] = len(vocab)
    return vocab


def solve(corpus: list[str], min_freq: int = 1, max_size: int | None = None) -> dict[str, int]:
    """Counter + one sort by (-count, word)."""
    _check(max_size)
    counts = Counter(w for line in corpus for w in line.lower().split())
    for s in SPECIALS:
        counts.pop(s, None)
    ranked = sorted((w for w, c in counts.items() if c >= min_freq), key=lambda w: (-counts[w], w))
    room = None if max_size is None else max_size - len(SPECIALS)
    vocab = {t: i for i, t in enumerate(SPECIALS)}
    for w in ranked[:room]:
        vocab[w] = len(vocab)
    return vocab


def encode(text: str, vocab: dict[str, int], add_bos_eos: bool = True) -> list[int]:
    ids = [vocab.get(w, UNK) for w in text.lower().split()]
    return [BOS, *ids, EOS] if add_bos_eos else ids


def decode(ids: list[int], vocab: dict[str, int], skip_specials: bool = True) -> str:
    inv = {i: t for t, i in vocab.items()}
    drop = {PAD, BOS, EOS} if skip_specials else set()
    return " ".join(inv[i] for i in ids if i not in drop)


# Minimal interview version
def minimal(corpus, min_freq=1, max_size=None):
    if max_size is not None and max_size < 4:
        raise ValueError("max_size too small")
    c = Counter(w for line in corpus for w in line.lower().split() if w not in SPECIALS)
    words = sorted((w for w in c if c[w] >= min_freq), key=lambda w: (-c[w], w))
    return {t: i for i, t in enumerate([*SPECIALS, *words][:max_size])}


def main() -> None:
    corpus = ["the cat sat", "the dog sat", "a cat"]
    v = solve(corpus)
    print(f"vocab: {sorted(v.items(), key=lambda kv: kv[1])}")
    ids = encode("The bird sat", v)
    print(f"encode 'The bird sat' -> {ids}; decode -> {decode(ids, v)!r}")
    print(f"decode without skipping: {decode(ids, v, skip_specials=False)!r}")
    print(f"min_freq=2: {list(solve(corpus, min_freq=2))}")
    print(f"max_size=6: {list(solve(corpus, max_size=6))}")
    print(f"empty corpus: {list(solve([]))}")
    print(f"literal <unk> in corpus: {list(solve(['<unk> <UNK> hi']))}")
    try:
        solve(corpus, max_size=3)
    except ValueError as e:
        print(f"max_size=3 -> ValueError: {e}")
    print(f"brute force agrees: {brute_force(corpus, 1, 7) == solve(corpus, 1, 7)}")
    print(f"minimal agrees: {minimal(corpus) == v}")


if __name__ == "__main__":
    main()
