import random

import pytest


@pytest.fixture
def bpe(load):
    m = load("ex03_bpe_encode_decode")
    t = load("ex02_bpe_train")
    merges, vocab = t.train_bpe(t.DATA.read_text(encoding="utf-8"), 120)
    return m, merges, vocab


@pytest.mark.parametrize("text", [
    "", " ", "the farmer feeds the goat.", "The ENGINEER repairs X-42!!",
    "café naïve 東京 🙂", "a\tb  \n\n  c", "🙂🙂🙂", "\u0000\u00ff\uffff", "ab" * 200,
])
def test_round_trip_arbitrary_text(bpe, text):
    m, merges, vocab = bpe
    ids = m.encode(text, merges)
    assert m.decode(ids, vocab) == text
    assert ids == m.encode_naive(text, merges)


def test_round_trip_random_unicode(bpe):
    m, merges, vocab = bpe
    rng = random.Random(38)
    alphabet = "abc xyz.\n\té東🙂"
    for _ in range(200):
        s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 30)))
        ids = m.encode(s, merges)
        assert m.decode(ids, vocab) == s and ids == m.encode_naive(s, merges)


def test_empty_and_unseen_bytes(bpe):
    m, merges, vocab = bpe
    assert m.encode("", merges) == [] and m.decode([], vocab) == ""
    assert m.encode("🙂", merges) == list("🙂".encode("utf-8"))


def test_merge_order_matters(load):
    t = load("ex02_bpe_train")
    m = load("ex03_bpe_encode_decode")
    merges, vocab = t.train_bpe("ab ab ab bc bc bc bc abc", 10)
    assert [vocab[256 + i] for i in range(len(merges))] == [b"bc", b" bc", b" a", b" ab"]
    # "abc": rank 0 (b,c) applies before anything else -> a|bc
    assert [vocab[i] for i in m.encode("abc", merges)] == [b"a", b"bc"]
    assert [vocab[i] for i in m.encode(" abc", merges)] == [b" a", b"bc"]


def test_reverse_merge_order_gives_other_tokens(bpe, load):
    m, merges, vocab = bpe
    t = load("ex02_bpe_train")
    ids = tuple(b" after")
    for k in reversed(range(len(merges))):                  # wrong: latest merge first
        ids = t.merge_ids(ids, merges[k], 256 + k)
    assert [vocab[i] for i in m.encode(" after", merges)] == [b" after"]
    assert [vocab[i] for i in ids] == [b" a", b"f", b"t", b"er"]


def test_longest_match_differs_from_bpe(bpe):
    m, merges, vocab = bpe
    assert [vocab[i] for i in m.encode(" dinner", merges)] == [b" d", b"in", b"n", b"er"]
    assert [vocab[i] for i in m.encode_longest_match(" dinner", vocab)] == [b" d", b"in", b"ne", b"r"]


def test_stream_decoder_buffers_partial_chars(bpe):
    m, merges, vocab = bpe
    ids = m.encode("é🙂x", merges)
    sd = m.StreamDecoder(vocab)
    parts = [sd.feed(i) for i in ids] + [sd.flush()]
    assert "".join(parts) == "é🙂x"
    assert "\ufffd" not in "".join(parts)
    assert m.decode(ids[:2], vocab) != "é🙂x"[:2]             # cut inside the emoji


def test_unknown_id_raises(bpe):
    m, merges, vocab = bpe
    with pytest.raises(KeyError):
        m.decode([10**6], vocab)
