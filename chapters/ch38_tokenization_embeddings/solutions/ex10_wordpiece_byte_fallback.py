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
1. Brute force — ``wordpiece_word``: for each start, test substrings from longest to
   shortest: O(n^2) set lookups per word, each hashing O(n) characters -> O(n^3) chars.
2. Optimal    — ``wordpiece_trie``: walk the trie from ``i`` as far as it goes, keep the
   last end-of-piece node: O(n · L) per word for longest piece length L. Why move up:
   the substring loop hashes the same characters again and again.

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
    if not word:
        return []
    if len(word) > max_chars:
        return [UNK]
    pieces, i = [], 0
    while i < len(word):
        for end in range(len(word), i, -1):
            cand = word[i:end] if i == 0 else "##" + word[i:end]
            if cand in vocab:
                pieces.append(cand)
                i = end
                break
        else:
            return [UNK]                                  # no piece at position i
    return pieces


def build_tries(vocab: set[str]) -> tuple[dict, dict]:
    """Nested-dict tries; key None marks the end of a piece."""
    start, cont = {}, {}
    for tok in sorted(vocab):
        if tok == UNK:
            continue
        root, s = (cont, tok[2:]) if tok.startswith("##") else (start, tok)
        if not s:
            continue
        node = root
        for ch in s:
            node = node.setdefault(ch, {})
        node[None] = True
    return start, cont


def _longest(word: str, i: int, root: dict) -> int:
    """End index of the longest piece in root starting at word[i], or -1."""
    node, best = root, -1
    for j in range(i, len(word)):
        node = node.get(word[j])
        if node is None:
            break
        if None in node:
            best = j + 1
    return best


def wordpiece_trie(word: str, tries: tuple[dict, dict], max_chars: int = 100) -> list[str]:
    """Rung 2: same output as wordpiece_word, one trie walk per piece."""
    if not word:
        return []
    if len(word) > max_chars:
        return [UNK]
    start, cont = tries
    pieces, i = [], 0
    while i < len(word):
        end = _longest(word, i, start if i == 0 else cont)
        if end < 0:
            return [UNK]
        pieces.append(word[i:end] if i == 0 else "##" + word[i:end])
        i = end
    return pieces


def byte_fallback_word(word: str, vocab: set[str]) -> list[str]:
    """Never unknown: an unmatched character becomes its UTF-8 byte tokens."""
    pieces, i = [], 0
    while i < len(word):
        for end in range(len(word), i, -1):
            cand = word[i:end] if i == 0 else "##" + word[i:end]
            if cand in vocab:
                pieces.append(cand)
                i = end
                break
        else:
            pieces.extend(f"<0x{b:02X}>" for b in word[i].encode("utf-8"))
            i += 1
    return pieces


def decode_pieces(pieces: list[str]) -> str:
    """Inverse of byte_fallback_word for one word: glue ## pieces, rebuild bytes."""
    buf = bytearray()
    for p in pieces:
        if p.startswith("<0x") and p.endswith(">") and len(p) == 6:
            buf.append(int(p[3:5], 16))
        else:
            buf.extend((p[2:] if p.startswith("##") else p).encode("utf-8"))
    return buf.decode("utf-8", errors="replace")


def tokenize(text: str, vocab: set[str], fallback: str = "unk") -> list[str]:
    fn = wordpiece_word if fallback == "unk" else byte_fallback_word
    return [p for w in text.split() for p in fn(w, vocab)]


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
