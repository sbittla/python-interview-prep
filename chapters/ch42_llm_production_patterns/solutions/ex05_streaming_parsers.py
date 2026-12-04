"""
Exercise 05 — Streaming Responses: SSE Framing, UTF-8 Splits, Streaming JSON   [Tier: ★ Core]
Chapter 42 · Pattern: incremental parser with carried-over state · Target time: 35 min

Problem
-------
A streamed LLM reply arrives as network chunks that can split anywhere: inside a multi-byte
UTF-8 character, inside a word, inside an event, inside a JSON string.

1. ``SSEParser.feed(data: bytes) -> list[str]``: server-sent events are lines
   ``data: <payload>`` and an event ends at a blank line (``\\n\\n``). Return the payloads of the
   events completed by this chunk (several ``data:`` lines in one event are joined with
   ``\\n``; other fields such as ``event:`` are ignored). ``close()`` raises ``ValueError`` if a
   partial event is left over.
2. ``JsonObjectStream.feed(text: str) -> list[dict]``: the model streams a JSON array of
   objects, ``[{...}, {...}]`` (or objects back to back). Return each top-level object as soon
   as its closing brace arrives. Braces and quotes inside strings, and escapes such as ``\\"``,
   must not confuse it. ``close()`` raises ``ValueError`` on an unfinished object.
3. ``stream_objects(client, chunks)`` wires both to ``MockLLM.stream`` and returns
   ``[(t, obj)]`` with the simulated time each object became available.

Examples
--------
>>> p = SSEParser(); p.feed(b'data: {"d": "caf\\xc3'), p.feed(b'\\xa9"}\\n\\n')
([], ['{"d": "café"}'])
>>> s = JsonObjectStream(); s.feed('[{"a": "}"'), s.feed('}, {"b"'), s.feed(': 2}]')
([], [{'a': '}'}], [{'b': 2}])

Constraints
-----------
- Output must not depend on where the chunks split (tests try every split point).
- Total work O(N) for N bytes/characters received.

Approach ladder
---------------
1. Brute force — buffer the whole reply, parse once at the end. O(N), but nothing reaches the
   user until the last chunk (time to first object = the whole stream). Why move up: streaming
   exists to cut time-to-first-token.
2. Improved   — after each chunk, try ``json.loads`` / ``raw_decode`` on the buffer
   (``reparse_each_chunk``). Early results, but each attempt rescans the buffer: O(N²/c) for
   chunks of c characters. Why move up: quadratic on long replies, and ``bytes.decode()`` per
   chunk raises ``UnicodeDecodeError`` on a split character.
3. Optimal    — incremental scanners that carry state across chunks: a UTF-8
   ``IncrementalDecoder`` plus a byte buffer cut at blank lines for SSE, and a
   (depth, in_string, escaped) state machine for JSON. Each character is examined O(1)
   times: O(N) total, objects released the moment they close.

Follow-ups
----------
- Stop sequences that straddle chunks need a held-back suffix (→ §39.9).
- Validate each object against a schema as it arrives (§42.11) and cancel the stream early on
  the first invalid one to save output tokens.
- A stream can fail midway: decide whether to keep what you showed, resume, or retry (§42.6).

Wrong-but-tempting
------------------
- ``chunk.decode("utf-8")`` per chunk: a character split across chunks raises.
- ``text.split("\\n\\n")`` per chunk: drops the partial event at the end of each chunk.
- Counting ``{`` and ``}`` without tracking strings: ``{"a": "}"}`` closes too early.
- Treating ``\\"`` as the end of a string, or forgetting that a chunk can end right after the
  backslash.
"""
from __future__ import annotations

import codecs
import json

from mockllm import MockLLM
from simclock import now, run


class SSEParser:
    def __init__(self) -> None:
        self._buf = b""

    def feed(self, data: bytes) -> list[str]:
        self._buf += data
        events = []
        while b"\n\n" in self._buf:            # a blank line ends an event
            raw, self._buf = self._buf.split(b"\n\n", 1)
            text = raw.decode("utf-8")         # complete event: every character is whole
            lines = [ln[5:].removeprefix(" ") for ln in text.split("\n") if ln.startswith("data:")]
            if lines:
                events.append("\n".join(lines))
        return events

    def close(self) -> None:
        if self._buf.strip():
            raise ValueError(f"stream ended inside an event: {self._buf[:20]!r}")


class Utf8Text:
    """Decode a byte stream to text chunk by chunk (holds back an incomplete character)."""

    def __init__(self) -> None:
        self._dec = codecs.getincrementaldecoder("utf-8")()

    def feed(self, data: bytes) -> str:
        return self._dec.decode(data)

    def close(self) -> str:
        return self._dec.decode(b"", final=True)     # raises if a character was cut off


class JsonObjectStream:
    def __init__(self) -> None:
        self._buf: list[str] = []
        self.depth, self.in_string, self.escaped = 0, False, False

    def feed(self, text: str) -> list[dict]:
        out = []
        for ch in text:
            if self.depth == 0:
                if ch == "{":
                    self.depth, self._buf = 1, ["{"]
                elif not (ch.isspace() or ch in "[],"):
                    raise ValueError(f"unexpected {ch!r} between objects")
                continue
            self._buf.append(ch)
            if self.in_string:
                if self.escaped:
                    self.escaped = False
                elif ch == "\\":
                    self.escaped = True
                elif ch == '"':
                    self.in_string = False
            elif ch == '"':
                self.in_string = True
            elif ch in "{[":
                self.depth += 1
            elif ch in "}]":
                self.depth -= 1
                if self.depth == 0:
                    out.append(json.loads("".join(self._buf)))
        return out

    def close(self) -> None:
        if self.depth:
            raise ValueError("stream ended inside an object")


def reparse_each_chunk(chunks: list[str]) -> tuple[list[dict], int]:
    """Rung 2: re-decode the whole buffer after every chunk. Returns (objects, chars scanned)."""
    buf, scanned, objs = "", 0, []
    dec = json.JSONDecoder()
    for c in chunks:
        buf += c
        objs, pos = [], 0
        while True:
            start = buf.find("{", pos)
            if start < 0:
                break
            try:
                obj, pos = dec.raw_decode(buf, start)
            except json.JSONDecodeError:
                break
            objs.append(obj)
        scanned += len(buf)
    return objs, scanned


async def stream_objects(client: MockLLM, chunks: list[bytes], delay: float = 0.2):
    sse, parser, got = SSEParser(), JsonObjectStream(), []
    async for chunk in client.stream(chunks, delay=delay):
        for payload in sse.feed(chunk):
            if payload == "[DONE]":
                continue
            for obj in parser.feed(json.loads(payload)["delta"]):
                got.append((now(), obj))
    sse.close()
    parser.close()
    return got


def sse_frames(text: str, piece: int) -> bytes:
    """Encode ``text`` as SSE events carrying ``{"delta": ...}`` of ``piece`` characters."""
    events = [json.dumps({"delta": text[i:i + piece]}, ensure_ascii=False)
              for i in range(0, len(text), piece)]
    return "".join(f"data: {e}\n\n" for e in events + ["[DONE]"]).encode("utf-8")


def main() -> None:
    p, u = SSEParser(), Utf8Text()
    print("SSE, 'é' split across chunks:", p.feed(b'data: {"d": "caf\xc3'), p.feed(b'\xa9"}\n\n'))
    print("per-chunk text decode:", repr(u.feed(b"caf\xc3")), repr(u.feed(b"\xa9!")))
    try:
        b"caf\xc3".decode("utf-8")
    except UnicodeDecodeError as exc:
        print("naive chunk.decode():", type(exc).__name__)

    reply = '[{"name": "café", "note": "a } and a \\" inside"}, {"name": "tea", "tags": ["x"]}]'
    s = JsonObjectStream()
    print("\nnaive brace count closes early at:", reply.index("}") + 1, "of", len(reply))
    pieces = [reply[i:i + 7] for i in range(0, len(reply), 7)]
    per_chunk = [s.feed(c) for c in pieces]
    print("objects per chunk:", [len(x) for x in per_chunk])
    objs, scanned = reparse_each_chunk(pieces)
    print(f"rung 2 rescans {scanned} chars for a {len(reply)}-char reply; same objects:",
          objs == [o for x in per_chunk for o in x])

    raw = sse_frames(reply, 5)
    net = [raw[i:i + 9] for i in range(0, len(raw), 9)]      # network chunks cut anywhere
    got = run(stream_objects(MockLLM(), net))
    print(f"\n{len(net)} network chunks, 0.2 s apart -> stream ends at t={len(net) * 0.2:.1f}")
    for t, obj in got:
        print(f"  t={t:.1f} {obj}")
    try:
        bad = JsonObjectStream()
        bad.feed('[{"a": "unterminated')
        bad.close()
    except ValueError as exc:
        print("truncated stream:", exc)


if __name__ == "__main__":
    main()
