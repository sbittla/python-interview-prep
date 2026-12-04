import random

import pytest

V = {"[UNK]", "un", "##aff", "##able", "play", "##ing", "##ed", "##er", "the", "player",
     "s", "##s", "a", "##b", "ab", "##bcd", "##c", "##d", "token", "##ize", "##r"}


@pytest.mark.parametrize("word, pieces", [
    ("unaffable", ["un", "##aff", "##able"]),
    ("playing", ["play", "##ing"]),
    ("players", ["player", "##s"]),          # longest first: player, not play + ##er
    ("abcd", ["ab", "##c", "##d"]),          # greedy, though a + ##bcd is shorter
    ("unaffablé", ["[UNK]"]),                # whole word unknown
    ("xplay", ["[UNK]"]),                    # first character unknown
    ("ing", ["[UNK]"]),                      # "ing" at word start != "##ing"
    ("", []),
])
def test_wordpiece_and_trie(load, word, pieces):
    m = load("ex10_wordpiece_byte_fallback")
    assert m.wordpiece_word(word, V) == pieces
    assert m.wordpiece_trie(word, m.build_tries(V)) == pieces


def test_max_chars(load):
    m = load("ex10_wordpiece_byte_fallback")
    assert m.wordpiece_word("a" * 101, V) == ["[UNK]"]
    assert m.wordpiece_trie("a" * 101, m.build_tries(V)) == ["[UNK]"]
    assert m.wordpiece_word("ab", V, max_chars=1) == ["[UNK]"]


def test_trie_matches_loop_random(load):
    m = load("ex10_wordpiece_byte_fallback")
    tries = m.build_tries(V)
    rng = random.Random(38)
    for _ in range(500):
        w = "".join(rng.choice("abcdusingplé") for _ in range(rng.randint(0, 9)))
        assert m.wordpiece_trie(w, tries) == m.wordpiece_word(w, V)


def test_byte_fallback(load):
    m = load("ex10_wordpiece_byte_fallback")
    assert m.byte_fallback_word("playé", V) == ["play", "<0xC3>", "<0xA9>"]
    assert m.byte_fallback_word("🙂", V) == ["<0xF0>", "<0x9F>", "<0x99>", "<0x82>"]
    assert "[UNK]" not in m.tokenize("the player unaffablé 🙂", V, fallback="bytes")
    assert m.tokenize("the player unaffablé", V) == ["the", "player", "[UNK]"]
    assert m.tokenize("", V) == []


def test_byte_fallback_round_trip_random(load):
    m = load("ex10_wordpiece_byte_fallback")
    rng = random.Random(7)
    for _ in range(300):
        w = "".join(rng.choice("abcdplayingé東🙂x") for _ in range(rng.randint(0, 10)))
        assert m.decode_pieces(m.byte_fallback_word(w, V)) == w
