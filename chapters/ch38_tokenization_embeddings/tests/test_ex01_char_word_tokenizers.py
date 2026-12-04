import pytest


def test_char_vocab_and_round_trip(load):
    m = load("ex01_char_word_tokenizers")
    v = m.build_char_vocab(["abc", "cab"])
    assert v == {"<pad>": 0, "<unk>": 1, "a": 2, "b": 3, "c": 4}
    assert m.char_encode("cabz", v) == [4, 2, 3, 1]
    assert m.char_decode([4, 0, 2, 3], v) == "cab"          # pad skipped
    assert m.char_decode([99], v) == "<unk>"


@pytest.mark.parametrize("text", ["", "a", "the cat sat.", "  spaces  kept  "])
def test_char_round_trip_on_seen_chars(load, text):
    m = load("ex01_char_word_tokenizers")
    v = m.build_char_vocab(["the cat sat. abcdefghijklmnopqrstuvwxyz"])
    assert m.char_decode(m.char_encode(text, v), v) == text


def test_char_unseen_maps_to_unk(load):
    m = load("ex01_char_word_tokenizers")
    v = m.build_char_vocab(["hi "])
    assert m.char_encode("hi 🙂H", v)[-2:] == [1, 1]


def test_word_split_and_vocab_order(load):
    m = load("ex01_char_word_tokenizers")
    assert m.word_split("Hello, world!") == ["hello", ",", "world", "!"]
    assert m.word_split("") == []
    v = m.build_word_vocab(["b a", "a c", "c b"], min_freq=1)
    assert list(v)[2:] == ["a", "b", "c"]                     # all count 2: alphabetical tie-break
    v2 = m.build_word_vocab(["x x y", "x z"], min_freq=2)
    assert list(v2) == ["<pad>", "<unk>", "x"]


def test_word_encode_oov(load):
    m = load("ex01_char_word_tokenizers")
    v = m.build_word_vocab(["the cat sleeps"])
    assert m.word_encode("The dog sleeps", v) == [v["the"], 1, v["sleeps"]]
    assert m.oov_rate("the dog", v) == 0.5
    assert m.oov_rate("", v) == 0.0
    assert m.word_decode(m.word_encode("the cat.", m.build_word_vocab(["the cat."])), m.build_word_vocab(["the cat."])) == "the cat."
