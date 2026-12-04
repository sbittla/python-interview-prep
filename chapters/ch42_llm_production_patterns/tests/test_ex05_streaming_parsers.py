import json
import random

import pytest

REPLY = '[{"name": "café", "note": "a } and a \\" inside {"}, {"n": [1, {"x": "]"}], "e": "\\\\"}]'
EXPECTED = json.loads(REPLY)


def test_examples(load):
    m = load("ex05_streaming_parsers")
    p = m.SSEParser()
    assert (p.feed(b'data: {"d": "caf\xc3'), p.feed(b'\xa9"}\n\n')) == ([], ['{"d": "café"}'])
    s = m.JsonObjectStream()
    assert (s.feed('[{"a": "}"'), s.feed('}, {"b"'), s.feed(': 2}]')) == ([], [{"a": "}"}], [{"b": 2}])


def _feed_all(parser, pieces):
    out = []
    for piece in pieces:
        out += parser.feed(piece)
    parser.close()
    return out


def test_json_every_split_point(load):
    m = load("ex05_streaming_parsers")
    for i in range(len(REPLY) + 1):                     # includes splits right after a backslash
        assert _feed_all(m.JsonObjectStream(), [REPLY[:i], REPLY[i:]]) == EXPECTED, i


def test_json_one_char_at_a_time_and_random_splits(load):
    m = load("ex05_streaming_parsers")
    assert _feed_all(m.JsonObjectStream(), list(REPLY)) == EXPECTED
    rng = random.Random(0)
    for _ in range(50):
        cuts = sorted(rng.sample(range(1, len(REPLY)), 6))
        pieces = [REPLY[a:b] for a, b in zip([0] + cuts, cuts + [len(REPLY)])]
        assert _feed_all(m.JsonObjectStream(), pieces) == EXPECTED


def test_json_object_released_as_soon_as_closed(load):
    m = load("ex05_streaming_parsers")
    s = m.JsonObjectStream()
    assert s.feed('[{"a": 1}') == [{"a": 1}]           # before the comma or the next object
    assert s.feed(', {"b": 2') == []


def test_json_ndjson_and_errors(load):
    m = load("ex05_streaming_parsers")
    assert _feed_all(m.JsonObjectStream(), ['{"a": 1}\n{"b"', ': 2}\n']) == [{"a": 1}, {"b": 2}]
    s = m.JsonObjectStream()
    s.feed('[{"a": "unterminated')
    with pytest.raises(ValueError):
        s.close()
    with pytest.raises(ValueError):
        m.JsonObjectStream().feed("hello")


def test_sse_every_byte_split(load):
    m = load("ex05_streaming_parsers")
    raw = m.sse_frames("héllo wörld 🙂 done", 4)
    want = m.SSEParser().feed(raw)
    assert want[-1] == "[DONE]"
    assert "".join(json.loads(e)["delta"] for e in want[:-1]) == "héllo wörld 🙂 done"
    for i in range(len(raw) + 1):                       # splits inside multi-byte characters too
        p = m.SSEParser()
        assert p.feed(raw[:i]) + p.feed(raw[i:]) == want, i


def test_sse_multiline_and_other_fields(load):
    m = load("ex05_streaming_parsers")
    p = m.SSEParser()
    assert p.feed(b"event: delta\ndata: a\ndata: b\n\n: comment\n\n") == ["a\nb"]
    p.feed(b"data: partial")
    with pytest.raises(ValueError):
        p.close()


def test_naive_decode_fails_incremental_works(load):
    m = load("ex05_streaming_parsers")
    with pytest.raises(UnicodeDecodeError):
        b"caf\xc3".decode("utf-8")
    u = m.Utf8Text()
    assert u.feed(b"caf\xc3") + u.feed(b"\xa9") + u.close() == "café"
    u = m.Utf8Text()
    u.feed(b"caf\xc3")
    with pytest.raises(UnicodeDecodeError):
        u.close()                                       # stream cut inside a character


def test_reparse_matches_but_rescans(load):
    m = load("ex05_streaming_parsers")
    pieces = [REPLY[i:i + 5] for i in range(0, len(REPLY), 5)]
    objs, scanned = m.reparse_each_chunk(pieces)
    assert objs == EXPECTED and scanned > 5 * len(REPLY)


def test_stream_objects_times(load):
    m = load("ex05_streaming_parsers")
    raw = m.sse_frames('[{"a": 1}, {"b": 2}]', 5)
    net = [raw[i:i + 9] for i in range(0, len(raw), 9)]
    got = m.run(m.stream_objects(m.MockLLM(), net))
    assert [o for _, o in got] == [{"a": 1}, {"b": 2}]
    assert got[0][0] < got[1][0] <= round(len(net) * 0.2, 6)
