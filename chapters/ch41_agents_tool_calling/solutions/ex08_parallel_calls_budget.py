"""
Exercise 08 — Parallel Tool Calls and Run Budgets                   [Tier: ★ Core]
Chapter 41 · Pattern: fan-out with ordered fan-in + pre-flight guards · Target time: 35 min

Problem
-------
Models can request several independent tool calls in one turn ("weather in Oslo, Lisbon and
Cairo"). Running them one by one wastes latency; running them in parallel must not scramble
which result belongs to which call. And every agent run needs hard limits.

The wire format adds one shape to Exercise 01's::

    {"type": "tool_calls", "calls": [{"id": "c1", "name": "...", "arguments": {...}}, ...]}

1. ``parse_turn(raw)`` returns ``Final`` or a non-empty ``list[ToolCall]`` (a single
   ``tool_call`` becomes a one-element list). Raise ``ModelOutputError`` for an empty or
   non-list ``calls``, a malformed call, or duplicate call ids.
2. ``run_calls_parallel(calls, registry, max_workers=4)`` executes the calls concurrently in a
   thread pool and returns one ``tool`` message per call **in call order**, each with its
   ``tool_call_id``. One failing call (unknown tool, bad arguments, exception) never affects the
   others: it becomes ``{"ok": false, "error": ...}``.
3. ``Budget(max_model_calls, max_tool_calls, max_tokens)`` and
   ``run_agent(llm, registry, question, budget)``: before each model call, stop with
   ``"budget:model_calls"`` or ``"budget:tokens"`` (prompt tokens, Exercise 07's counter) if the
   call would exceed the limit; before running a batch, stop with ``"budget:tool_calls"`` if the
   *whole* batch would not fit (never run half a batch). Unparseable replies get a corrective
   message. Return ``RunResult(answer, stop_reason, messages, budget)``.

Examples
--------
>>> parse_turn('{"type": "tool_call", "id": "a", "name": "f", "arguments": {}}')
[ToolCall(id='a', name='f', arguments={})]

Constraints
-----------
- Deterministic output whatever order the threads finish in.
- Tools are I/O-bound (network calls), so threads help despite the GIL (→ §28.4).

Approach ladder
---------------
1. Brute force — run the calls sequentially: correct, latency = sum of call latencies.
2. Improved   — threads appending results to a shared list as they finish: latency = max, but
   result order follows completion order, so ids and results get mismatched or must be re-sorted.
3. Optimal    — ``ThreadPoolExecutor.map`` (results come back in input order) and per-call
   error capture; latency ~ max of the calls (bounded by ``max_workers``); pre-flight budget
   checks so a run never *starts* a call that would exceed a limit, instead of noticing
   afterwards. The token budget checks prompt tokens only, so the total may overshoot by the
   last call's completion.

Hints
-----
- ``pool.map(fn, calls)`` yields results in the order of ``calls``.
- Count prompt tokens *before* calling the model; afterwards the money is spent.

Follow-ups
----------
- Should two identical calls in one batch run twice? Deduplicate reads; never deduplicate
  writes silently.
- When a budget stops the run, make one last tool-free call asking for the best answer so far.
- The asyncio version with ``Semaphore`` and ``gather`` is §42.2.
"""
from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from ex01_mock_llm import Final, ModelOutputError, ToolCall, parse_model_output, strip_code_fence
from ex02_tool_schema import ToolError, ToolRegistry
from ex07_conversation_memory import count_tokens, total_tokens


def parse_turn(raw: str) -> Final | list[ToolCall]:
    text = strip_code_fence(raw)
    try:
        obj = json.loads(text) if text.startswith("{") else None
    except json.JSONDecodeError:
        obj = None  # let the single-call parser produce the precise error
    if isinstance(obj, dict) and obj.get("type") == "tool_calls":
        calls = obj.get("calls")
        if not isinstance(calls, list) or not calls:
            raise ModelOutputError("tool_calls.calls must be a non-empty list")
        parsed = []
        for c in calls:
            if not isinstance(c, dict):
                raise ModelOutputError("each call must be an object")
            out = parse_model_output(json.dumps({**c, "type": "tool_call"}))
            parsed.append(out)
        ids = [c.id for c in parsed]
        if len(set(ids)) != len(ids):
            raise ModelOutputError(f"duplicate call ids: {ids}")
        return parsed
    out = parse_model_output(raw)
    return out if isinstance(out, Final) else [out]


def _run_one(registry: ToolRegistry, call: ToolCall) -> dict:
    try:
        payload = {"ok": True, "result": registry.call(call.name, call.arguments)}
    except ToolError as exc:
        payload = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    except Exception as exc:  # noqa: BLE001 - a tool bug must not kill its siblings
        payload = {"ok": False, "error": f"tool raised {type(exc).__name__}: {exc}"}
    return {"role": "tool", "tool_call_id": call.id, "name": call.name,
            "content": json.dumps(payload, sort_keys=True)}


def run_calls_parallel(calls: list[ToolCall], registry: ToolRegistry, max_workers: int = 4) -> list[dict]:
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(lambda c: _run_one(registry, c), calls))


@dataclass
class Budget:
    max_model_calls: int = 6
    max_tool_calls: int = 10
    max_tokens: int = 2_000
    model_calls: int = 0
    tool_calls: int = 0
    tokens: int = 0


@dataclass
class RunResult:
    answer: str | None
    stop_reason: str
    messages: list[dict]
    budget: Budget


def run_agent(llm, registry: ToolRegistry, question: str, budget: Budget) -> RunResult:
    messages = [{"role": "system", "content": "Use tools; independent calls may go in one turn."},
                {"role": "user", "content": question}]

    def stop(reason: str, answer: str | None = None) -> RunResult:
        return RunResult(answer, reason, messages, budget)

    while True:
        if budget.model_calls >= budget.max_model_calls:
            return stop("budget:model_calls")
        prompt_tokens = total_tokens(messages)
        if budget.tokens + prompt_tokens > budget.max_tokens:
            return stop("budget:tokens")
        raw = llm.complete(messages, registry.schemas())
        budget.model_calls += 1
        budget.tokens += prompt_tokens + count_tokens({"content": raw})
        messages.append({"role": "assistant", "content": raw})
        try:
            turn = parse_turn(raw)
        except ModelOutputError as exc:
            messages.append({"role": "user", "content": f"Invalid reply ({exc}). Use valid JSON."})
            continue
        if isinstance(turn, Final):
            return stop("final", turn.content)
        if budget.tool_calls + len(turn) > budget.max_tool_calls:
            return stop("budget:tool_calls")
        budget.tool_calls += len(turn)
        messages.extend(run_calls_parallel(turn, registry))


# ---- demo tools and mock models ------------------------------------------------------------
TEMPS = {"Oslo": 4, "Lisbon": 19, "Cairo": 31}


def get_weather(city: str) -> dict:
    """Current temperature in Celsius.

    Args:
        city: City name.
    """
    if city not in TEMPS:
        raise LookupError(f"no station for {city!r}")
    return {"city": city, "temp_c": TEMPS[city]}


def build_registry() -> ToolRegistry:
    reg = ToolRegistry()
    reg.register(get_weather)
    return reg


class FanOutModel:
    """Turn 1: one parallel batch (one call per capitalised city). Turn 2: answer."""

    def complete(self, messages: list[dict], tools: list[dict]) -> str:
        results = [json.loads(m["content"]) for m in messages if m["role"] == "tool"]
        if not results:
            words = messages[1]["content"].replace(",", " ").replace("?", " ").split()
            cities = [w for w in words if w[0].isupper() and w not in {"Compare", "Which"}]
            return json.dumps({"type": "tool_calls", "calls": [
                {"id": f"c{i}", "name": "get_weather", "arguments": {"city": c}}
                for i, c in enumerate(cities, 1)]})
        ok = [r["result"] for r in results if r["ok"]]
        hottest = max(ok, key=lambda r: r["temp_c"])
        return json.dumps({"type": "final", "content": f"{hottest['city']} is warmest "
                           f"({hottest['temp_c']} C); {len(results) - len(ok)} lookup(s) failed."})


class GreedyModel:
    """Never answers: asks for four more calls every turn."""

    def complete(self, messages: list[dict], tools: list[dict]) -> str:
        n = len(messages)
        return json.dumps({"type": "tool_calls", "calls": [
            {"id": f"g{n}_{i}", "name": "get_weather", "arguments": {"city": "Oslo"}} for i in range(4)]})


class ChattyModel:
    """Never answers: long replies of an unknown type (unparseable) that eat the token budget."""

    def complete(self, messages: list[dict], tools: list[dict]) -> str:
        return json.dumps({"type": "thought", "content": "Let me think about this carefully " * 20})


def main() -> None:
    reg = build_registry()
    print("== parse_turn")
    for raw in ['{"type": "tool_calls", "calls": [{"id": "a", "name": "f", "arguments": {}},'
                ' {"id": "a", "name": "g", "arguments": {}}]}',
                '{"type": "tool_calls", "calls": []}',
                '{"type": "tool_calls", "calls": [{"id": "a", "arguments": {}}]}']:
        try:
            print("  ", parse_turn(raw))
        except ModelOutputError as exc:
            print("   ModelOutputError:", exc)

    print("== one turn, three parallel calls (one fails)")
    res = run_agent(FanOutModel(), reg, "Compare Oslo, Atlantis and Cairo?", Budget())
    for m in res.messages:
        if m["role"] == "tool":
            print(f"   tool {m['tool_call_id']}: {m['content']}")
    b = res.budget
    print(f"   stop={res.stop_reason} answer={res.answer!r}")
    print(f"   model_calls={b.model_calls} tool_calls={b.tool_calls} tokens={b.tokens}")

    print("== budgets")
    for label, model, budget in [("greedy", GreedyModel(), Budget(max_tool_calls=10)),
                                 ("chatty", ChattyModel(), Budget(max_tokens=600)),
                                 ("chatty, many calls", ChattyModel(), Budget(max_model_calls=2))]:
        r = run_agent(model, reg, "Weather?", budget)
        print(f"   {label:18} stop={r.stop_reason:18} model_calls={r.budget.model_calls} "
              f"tool_calls={r.budget.tool_calls} tokens={r.budget.tokens}")


if __name__ == "__main__":
    main()
