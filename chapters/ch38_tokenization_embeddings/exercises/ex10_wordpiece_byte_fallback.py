"""
Exercise 10 — WordPiece Greedy Longest-Match, [UNK] and Byte Fallback  [Tier: ◆ Extended]
Chapter 38 · Pattern: greedy longest prefix match / trie · Target time: 30 min

Problem
-------
BPE (Exercises 02-03) encodes by replaying merges. WordPiece-style tokenizers encode by
**greedy longest-match-first** against a fixed vocabulary:

- ``wordpiece_word(word, vocab)``: starting at position 0, take the longest vocabulary
  entry that matches; pieces after the first are looked up with a ``##`` prefix
  (``"playing" -> ["play", "##ing"]``). If some position has no match at all, the whole
  word becomes ``["[UNK]"]`` (BERT-style behaviour). Words longer than ``max_chars``
  also become ``["[UNK]"]``.
- ``wordpiece_trie(word, trie)``: the same output, using a character trie so each step
  walks forward once instead of testing every substring.
- ``byte_fallback_word(word, vocab)``: like ``wordpiece_word``, but where nothing matches,
  emit the UTF-8 bytes of that one character as ``<0xNN>`` tokens and continue. Nothing is
  ever unknown, and ``decode_pieces`` restores the word exactly. (SentencePiece offers a
  byte-fallback option of this kind.)
- ``tokenize(text, vocab, fallback)``: split on whitespace, tokenize each word.

Examples
--------
>>> V = {"un", "##aff", "##able", "play", "##ing", "[UNK]"}
>>> wordpiece_word("unaffable", V)
['un', '##aff', '##able']
>>> wordpiece_word("unaffablé", V)
['[UNK]']
>>> byte_fallback_word("playé", V)
['play', '<0xC3>', '<0xA9>']

Constraints
-----------
- Deterministic; the vocabulary is a set of strings.
- ``decode_pieces(byte_fallback_word(w, V)) == w`` for every word w.

Edge cases
----------
- Empty word -> ``[]``; empty text -> ``[]``.
- A word whose first character is unknown but the rest is known.
- Non-ASCII (é is 2 bytes, an emoji 4): byte fallback emits one token per byte.
- Word longer than ``max_chars`` -> ``["[UNK]"]``.

Hints
-----
- For position ``i`` try ``end = len(word), len(word) - 1, ..., i + 1``; prefix ``"##"``
  when ``i > 0``.
- Trie: two tries, one for word-initial pieces and one for ``##`` pieces (stored without
  the ``##``); walk from ``i`` and remember the last node that ends a piece.

Approach ladder
---------------
Rungs to implement (complexities and reasoning: see the manuscript / solutions):
- Brute force: ``wordpiece_word``
- Optimal: ``wordpiece_trie``

Wrong but tempting
------------------
- Assuming greedy longest-match gives the *fewest* pieces: with ``{"ab", "a", "##bcd",
  "##c", "##d"}``, ``"abcd"`` greedily becomes ``ab ##c ##d`` (3), but ``a ##bcd`` (2)
  exists. Greedy is the defined behaviour, not an optimum.
- Emitting ``[UNK]`` only for the unmatched character: the classic algorithm drops the
  whole word.
- Byte fallback that emits ``<0xNN>`` for a whole word instead of one character, or that
  decodes each byte token separately (multi-byte characters break).
- Forgetting the ``##`` prefix after the first piece: ``"ing"`` (word start) and
  ``"##ing"`` (continuation) are different tokens.

Follow-ups
----------
- How is a WordPiece vocabulary trained? (Like BPE, but a merge is scored by how much it
  raises corpus likelihood, roughly count(ab) / (count(a)·count(b)).)
- Byte-level BPE vs byte fallback: the first has bytes as its *base*; the second keeps
  characters as the base and uses bytes only for misses.
"""
from __future__ import annotations

UNK = "[UNK]"


def wordpiece_word(word: str, vocab: set[str], max_chars: int = 100) -> list[str]:
    """Rung 1: substring loop, longest first."""
    raise NotImplementedError("TODO")


def build_tries(vocab: set[str]) -> tuple[dict, dict]:
    """Nested-dict tries; key None marks the end of a piece."""
    raise NotImplementedError("TODO")


def _longest(word: str, i: int, root: dict) -> int:
    """End index of the longest piece in root starting at word[i], or -1."""
    raise NotImplementedError("TODO")


def wordpiece_trie(word: str, tries: tuple[dict, dict], max_chars: int = 100) -> list[str]:
    """Rung 2: same output as wordpiece_word, one trie walk per piece."""
    raise NotImplementedError("TODO")


def byte_fallback_word(word: str, vocab: set[str]) -> list[str]:
    """Never unknown: an unmatched character becomes its UTF-8 byte tokens."""
    raise NotImplementedError("TODO")


def decode_pieces(pieces: list[str]) -> str:
    """Inverse of byte_fallback_word for one word: glue ## pieces, rebuild bytes."""
    raise NotImplementedError("TODO")


def tokenize(text: str, vocab: set[str], fallback: str = "unk") -> list[str]:
    raise NotImplementedError("TODO")


def main() -> None:
    V = {"[UNK]", "un", "##aff", "##able", "play", "##ing", "##ed", "##er", "the", "player",
         "s", "##s", "a", "##b", "ab", "##bcd", "##c", "##d", "token", "##ize", "##r"}
    tries = build_tries(V)
    for w in ["unaffable", "playing", "players", "tokenizer", "unaffablé", "playé", "", "abcd"]:
        wp = wordpiece_word(w, V)
        same = wp == wordpiece_trie(w, tries)
        bf = byte_fallback_word(w, V)
        print(f"{w!r:12} wordpiece={wp}  trie same: {same}")
        print(f"{'':12} byte-fallback={bf}  decodes back: {decode_pieces(bf) == w}")
    print(f"\n'abcd' greedy pieces: {wordpiece_word('abcd', V)}  but ['a', '##bcd'] is shorter")
    print(f"tokenize unk:      {tokenize('the player unaffablé 🙂', V)}")
    print(f"tokenize fallback: {tokenize('the player unaffablé 🙂', V, fallback='bytes')}")
    print(f"word over max_chars: {wordpiece_word('a' * 101, V)}")


if __name__ == "__main__":
    main()
