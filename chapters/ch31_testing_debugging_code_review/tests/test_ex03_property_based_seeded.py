import random

import pytest

M = "ex03_property_based_seeded"


@pytest.mark.parametrize("s, code", [("", ""), ("a", "a1"), ("aaabcc", "a3b1c2"),
                                     ("a" * 12 + "b", "a12b1"), ("abab", "a1b1a1b1")])
def test_encode_decode_examples(load, s, code):
    m = load(M)
    assert m.rle_encode(s) == code
    assert m.rle_decode(code) == s


@pytest.mark.parametrize("seed", range(5))
def test_properties_hold_for_correct_code(load, seed):
    m = load(M)
    for prop in (m.roundtrip(m.rle_decode), m.canonical, m.size_bound):
        assert m.find_counterexample(prop, seed, trials=200) is None


def test_generator_is_reproducible(load):
    m = load(M)
    a = [m.random_run_string(random.Random(9)) for _ in range(1)]
    b = [m.random_run_string(random.Random(9)) for _ in range(1)]
    assert a == b and set("".join(a)) <= set("abc")


def test_buggy_decoder_found_and_shrunk_to_minimal(load):
    m = load(M)
    prop = m.roundtrip(m.rle_decode_buggy)
    assert prop("aaabcc")                      # hand-picked example misses the bug
    failing = m.find_counterexample(prop, seed=0)
    assert failing is not None
    assert m.shrink(prop, failing) == "a" * 10


def test_shrink_reaches_minimal_failing_input(load):
    m = load(M)
    assert m.shrink(lambda s: False, "abc") == ""          # everything fails: shrinks to empty
    assert m.shrink(lambda s: len(s) < 3, "abcdef") == "aaa"
