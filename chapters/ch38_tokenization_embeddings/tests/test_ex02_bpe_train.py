import pytest

CORPUS = "low low low lower lower newest newest newest widest widest"


def test_toy_merges_and_tie_break(load):
    m = load("ex02_bpe_train")
    merges, vocab = m.train_bpe("aaab aaab", 5)
    assert [vocab[256 + i] for i in range(len(merges))] == [b"aa", b"ab", b"aaab"]
    assert merges[1] == (97, 98)                              # tie: smallest pair wins over (256, 97)


def test_best_pair_ignores_insertion_order(load):
    from collections import Counter
    m = load("ex02_bpe_train")
    c1 = Counter({(5, 9): 3, (2, 7): 3, (1, 1): 2})
    c2 = Counter({(1, 1): 2, (2, 7): 3, (5, 9): 3})
    assert m.best_pair(c1) == m.best_pair(c2) == ((2, 7), 3)


def test_merge_order_is_learned_order(load):
    m = load("ex02_bpe_train")
    merges, vocab = m.train_bpe(CORPUS, 10)
    # each new token is built only from bytes or EARLIER tokens
    for k, (a, b) in enumerate(merges):
        assert a < 256 + k and b < 256 + k
        assert vocab[256 + k] == vocab[a] + vocab[b]
    assert len(set(merges)) == len(merges)


def test_naive_rung_matches(load):
    m = load("ex02_bpe_train")
    text = m.DATA.read_text(encoding="utf-8")
    assert m.train_bpe_naive(text, 60)[0] == m.train_bpe(text, 60)[0]
    assert m.train_bpe_naive(CORPUS, 20) == m.train_bpe(CORPUS, 20)


def test_deterministic_and_stops_early(load):
    m = load("ex02_bpe_train")
    assert m.train_bpe(CORPUS, 15) == m.train_bpe(CORPUS, 15)
    merges, _ = m.train_bpe("abc", 10)                        # every pair occurs once
    assert merges == []
    assert m.train_bpe("", 5)[0] == []


def test_merges_do_not_cross_pretokens(load):
    m = load("ex02_bpe_train")
    merges, vocab = m.train_bpe("ab ab ab ab", 10)
    assert all(b" " not in vocab[256 + k][1:] for k in range(len(merges)))


def test_merge_ids_overlap(load):
    m = load("ex02_bpe_train")
    assert m.merge_ids((1, 1, 1), (1, 1), 9) == (9, 1)
    assert m.merge_ids((1, 1, 1, 1), (1, 1), 9) == (9, 9)
    assert m.merge_ids((), (1, 1), 9) == ()


@pytest.mark.parametrize("text", ["", "hello world", "a\tb\n\nc  ", "naïve 東京 🙂!"])
def test_pretokenize_is_lossless(load, text):
    m = load("ex02_bpe_train")
    assert "".join(m.pretokenize(text)) == text
