"""Deterministic mock LLM client shared by the Chapter 42 exercises (a helper, not an exercise).

Everything runs on the virtual clock in ``simclock.py``: a "1 second" call finishes instantly in
wall-clock time and ``simclock.now()`` reports exact simulated seconds. No network, no API keys.

Script entries (one is consumed per call; a per-prompt queue in ``by_prompt`` wins, then the
shared ``script`` list, then ``default``):

    "ok" | "ok:<s>"      success after ``latency`` (or ``<s>``) seconds
    "503" | "503:<s>"    ServerError (retryable) after the latency
    "429:<s>"            RateLimitError at once, carrying ``retry_after = <s>``
    "400"                BadRequestError at once (not retryable)
    "hang"               never answers (sleeps 3600 s); only a timeout or a cancel ends it
    "lost"               the server *does the work* (``executions`` += 1) but the reply is lost:
                         ServerError after the latency, as when a connection resets

``outages=[(start, end), ...]`` turns every call that *starts* in ``[start, end)`` into a 503.
``idempotency_key``: the server stores the response of every executed request under its key and
replays it for a repeated key without executing again.
"""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import AsyncIterator, Iterable, Sequence

from simclock import now


class LLMError(Exception):
    retryable = False


class RateLimitError(LLMError):
    retryable = True

    def __init__(self, retry_after: float = 0.0) -> None:
        super().__init__(f"429 rate limited (retry after {retry_after:g}s)")
        self.retry_after = retry_after


class ServerError(LLMError):
    retryable = True          # 500/503, overloaded, connection reset


class BadRequestError(LLMError):
    retryable = False         # 400: the same request will fail again


def count_tokens(text: str) -> int:
    """Stand-in tokenizer: whitespace words (real systems use the model's tokenizer)."""
    return len(text.split())


@dataclass(frozen=True)
class Response:
    text: str
    input_tokens: int
    output_tokens: int
    model: str


class MockLLM:
    def __init__(self, script: Iterable[str] = (), *, latency: float = 1.0, default: str = "ok",
                 by_prompt: dict[str, Sequence[str]] | None = None,
                 outages: Iterable[tuple[float, float]] = (), name: str = "mock-large") -> None:
        self.script = list(script)
        self.by_prompt = {p: list(s) for p, s in (by_prompt or {}).items()}
        self.latency, self.default, self.name = latency, default, name
        self.outages = list(outages)
        self.log: list[tuple[float, str, str]] = []      # (simulated time, prompt, event)
        self.in_flight = self.peak = 0
        self.executions = 0                              # requests the server actually ran
        self._store: dict[str, Response] = {}            # idempotency key -> stored response

    def _next(self, prompt: str) -> str:
        queue = self.by_prompt.get(prompt)
        if queue:
            return queue.pop(0)
        return self.script.pop(0) if self.script else self.default

    def calls(self, event: str = "start") -> int:
        return sum(1 for _, _, e in self.log if e == event)

    async def complete(self, prompt: str, *, max_tokens: int = 16,
                       idempotency_key: str | None = None) -> Response:
        if idempotency_key is not None and idempotency_key in self._store:
            await asyncio.sleep(0)
            self.log.append((now(), prompt, "replayed"))
            return self._store[idempotency_key]
        kind, _, arg = self._next(prompt).partition(":")
        if any(a <= now() < b for a, b in self.outages):
            kind = "503"
        self.in_flight += 1
        self.peak = max(self.peak, self.in_flight)
        self.log.append((now(), prompt, "start"))
        try:
            if kind == "429":
                await asyncio.sleep(0)
                raise RateLimitError(float(arg or 0))
            if kind == "400":
                await asyncio.sleep(0)
                raise BadRequestError("400 bad request")
            await asyncio.sleep(3600.0 if kind == "hang" else float(arg) if arg else self.latency)
            if kind == "503":
                raise ServerError("503 overloaded")
            self.executions += 1
            text = f"answer({prompt})"
            resp = Response(text, count_tokens(prompt), min(max_tokens, count_tokens(text)),
                            self.name)
            if idempotency_key is not None:
                self._store[idempotency_key] = resp
            if kind == "lost":
                raise ServerError("connection reset after the server finished")
            self.log.append((now(), prompt, "ok"))
            return resp
        except asyncio.CancelledError:
            self.log.append((now(), prompt, "cancelled"))
            raise
        except LLMError as exc:
            self.log.append((now(), prompt, type(exc).__name__))
            raise
        finally:
            self.in_flight -= 1

    async def stream(self, chunks: Sequence, *, delay: float = 0.2,
                     fail_after: int | None = None) -> AsyncIterator:
        """Yield the scripted ``chunks`` (str or bytes), one every ``delay`` seconds.
        ``fail_after=n`` raises ServerError instead of chunk n (0-based)."""
        for i, chunk in enumerate(chunks):
            if fail_after is not None and i == fail_after:
                raise ServerError("stream interrupted")
            await asyncio.sleep(delay)
            yield chunk
