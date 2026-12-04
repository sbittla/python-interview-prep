"""
Exercise 05 — Hashed Bag-of-Words Embeddings                      [Tier: ★ Core]
Chapter 38 · Pattern: feature hashing / deterministic embedder · Target time: 20 min

Problem
-------
Build a tiny, fully deterministic text embedder with the *hashing trick*:

- ``features(text)``: lowercase word unigrams plus character trigrams of each word padded
  with ``#`` (``"cat" -> "#ca", "cat", "at#"``), prefixed ``w:`` and ``c:`` so the word
  ``cat`` and the trigram ``cat`` are different features.
- ``stable_hash(s)``: a 64-bit integer from ``hashlib.blake2b(digest_size=8)`` of the
  UTF-8 bytes. (Python's ``hash()`` is salted per process for strings, so it would give
  different vectors every run.)
- ``embed(text, dim)``: for each feature, bucket ``h % dim`` and sign ``+1/-1`` from the
  top bit (bit 63) of the hash: the *signed* hashing trick, so two features that share a
  bucket cancel or add with equal probability instead of always adding. Return the
  L2-normalised vector (text without word characters -> zero vector).

This is **not** a learned embedding: it captures surface overlap only. Real systems use a
trained neural encoder; we use this stand-in because it is reproducible, needs no
downloads, and has the same interface (text -> unit vector).

Examples
--------
>>> features("Cat")
['w:cat', 'c:#ca', 'c:cat', 'c:at#']
>>> float(np.linalg.norm(embed("the cat sleeps", 64)))
1.0

Constraints
-----------
- Same text -> bit-identical vector across runs and machines.

Edge cases
----------
- Empty text / punctuation only -> zero vector (not NaN).
- Unseen words and typos still share character trigrams with known words.
- ``dim`` small -> many collisions; ``dim`` must be >= 1.

Hints
-----
- A plain loop over features is fine; texts are short.
- With n distinct keys in D buckets, a random hash puts a given key in a shared bucket with
  probability 1 - (1 - 1/D)^(n-1).

Approach ladder
---------------
1. Brute force — build an explicit vocabulary and one-hot/TF vectors (``vocab_vectors``):
   dimension grows with the corpus and unseen words are dropped. O(F) per text, O(|V|) dim.
2. Optimal    — hash features into a fixed D: O(F) per text, O(D) memory, no vocabulary to
   store, unseen words and typos handled via character n-grams. Cost: collisions, and no
   meaning beyond overlap ("car" and "automobile" share nothing).

Wrong but tempting
------------------
- ``hash(feature)``: different vectors in every process (PYTHONHASHSEED).
- A checksum such as ``zlib.crc32`` as the hash: stable, but its low bits are a linear
  function of the input, so structured keys (``word0`` ... ``word199``) can collide far
  less, or far more, than a random hash would. The demo prints the *share of keys that
  sit in a shared bucket* (a fraction, not a bucket count): at D = 1024 crc32 gives 0.000,
  blake2b 0.200, a random hash expects 0.177; at D = 256 crc32 gives 0.360 vs 0.541.
- Unsigned hashing: every collision adds, biasing all similarities upward.

Follow-ups
----------
- Why add character n-grams? (Robust to typos/morphology: "repair" vs "repairs".)
- How would you weight common words down? (IDF weights per feature, fitted on a corpus.)
"""
from __future__ import annotations

import hashlib
import re
import zlib
from collections import Counter

import numpy as np


def stable_hash(s: str) -> int:
    return int.from_bytes(hashlib.blake2b(s.encode("utf-8"), digest_size=8).digest(), "little")


def features(text: str) -> list[str]:
    feats: list[str] = []
    for w in re.findall(r"\w+", text.lower()):
        feats.append("w:" + w)
        padded = f"#{w}#"
        feats.extend("c:" + padded[i:i + 3] for i in range(len(padded) - 2))
    return feats


def embed(text: str, dim: int = 256) -> np.ndarray:
    if dim < 1:
        raise ValueError("dim must be >= 1")
    v = np.zeros(dim, dtype=np.float64)
    for f in features(text):
        h = stable_hash(f)
        sign = -1.0 if (h >> 63) & 1 else 1.0
        v[h % dim] += sign
    n = np.linalg.norm(v)
    return v / n if n > 0 else v


def embed_many(texts: list[str], dim: int = 256) -> np.ndarray:
    return np.stack([embed(t, dim) for t in texts]) if texts else np.zeros((0, dim))


def vocab_vectors(texts: list[str]) -> tuple[dict[str, int], np.ndarray]:
    """Rung 1: explicit word vocabulary, L2-normalised count vectors."""
    vocab = {w: i for i, w in enumerate(sorted({w for t in texts for w in re.findall(r"\w+", t.lower())}))}
    X = np.zeros((len(texts), len(vocab)))
    for r, t in enumerate(texts):
        for w in re.findall(r"\w+", t.lower()):
            X[r, vocab[w]] += 1
    norms = np.linalg.norm(X, axis=1, keepdims=True)
    return vocab, np.divide(X, norms, out=np.zeros_like(X), where=norms > 0)


def collision_rate(words: list[str], dim: int, hash_fn=stable_hash) -> float:
    """Fraction of distinct words whose bucket is shared with another word."""
    uniq = sorted(set(words))
    if not uniq:
        return 0.0
    bucket = {w: hash_fn("w:" + w) % dim for w in uniq}
    load = Counter(bucket.values())
    return sum(load[bucket[w]] > 1 for w in uniq) / len(uniq)


def expected_collision_rate(n: int, dim: int) -> float:
    return 1.0 - (1.0 - 1.0 / dim) ** (n - 1) if n > 0 else 0.0


def main() -> None:
    print(f"features('Cat'): {features('Cat')}")
    print(f"stable_hash('w:cat') = {stable_hash('w:cat')}  (same every run)")
    v = embed("the cat sleeps", 16)
    print(f"embed dim=16: {np.round(v, 3).tolist()}")
    print(f"norm: {np.linalg.norm(v):.4f}  empty text norm: {np.linalg.norm(embed('', 16)):.1f}"
          f"  '?!' norm: {np.linalg.norm(embed('?!', 16)):.1f}")

    texts = ["the engineer repairs the laptop",
             "an engineer repaired my laptops",
             "the farmer feeds the goat",
             "stock prices fell sharply today"]
    E = embed_many(texts, 256)
    _, X = vocab_vectors(texts)
    print("\ncosine to text[0]   hashed  word-counts")
    for t, s, x in zip(texts, E @ E[0], X @ X[0]):
        print(f"  {s:6.3f}  {x:6.3f}  {t}")
    print("word counts miss repairs~repaired and laptop~laptops; trigrams catch them")

    def crc(s: str) -> int:
        return zlib.crc32(s.encode("utf-8"))

    synth = [f"word{i}" for i in range(200)]
    print("\nshare of keys in a shared bucket, 200 keys word0..word199:")
    print("   dim  blake2b  crc32  random-hash expectation")
    for dim in [64, 256, 1024, 4096]:
        print(f"  {dim:4d}   {collision_rate(synth, dim):.3f}  {collision_rate(synth, dim, crc):.3f}"
              f"   {expected_collision_rate(200, dim):.3f}")


if __name__ == "__main__":
    main()
