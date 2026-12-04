"""
Exercise 01 — A Deterministic Mock LLM and an Output Parser        [Tier: ★ Core]
Chapter 41 · Pattern: test double + defensive parsing · Target time: 25 min

Problem
-------
Agent code is hard to test against a real model: answers vary, calls cost money and need a network.
Build two deterministic stand-ins and the parser every agent needs:

1. ``ScriptedLLM(responses)`` returns its canned responses in order, one per ``complete(messages)``
   call, and records a copy of every message list it was shown. Running out of script is an error.
2. ``RuleBasedLLM(rules, default)`` looks at the *last* message's content and returns the response
   of the first rule whose regex matches (a rule's response is a function of the regex match).
3. ``parse_model_output(raw)`` turns raw model text into either ``ToolCall(id, name, arguments)``
   or ``Final(content)``. The wire format is JSON:
   ``{"type": "tool_call", "id": "call_1", "name": "get_weather", "arguments": {"city": "Oslo"}}``
   or ``{"type": "final", "content": "..."}``. Plain text (not starting with ``{``) is a final
   answer. Models often wrap JSON in ```json fences and sometimes send ``arguments`` as a JSON
   *string*; accept both. Anything else malformed raises ``ModelOutputError``.

Examples
--------
>>> parse_model_output('{"type": "final", "content": "hi"}')
Final(content='hi')
>>> parse_model_output('```json\\n{"type":"tool_call","id":"c1","name":"f","arguments":"{}"}\\n```')
ToolCall(id='c1', name='f', arguments={})

Constraints
-----------
- Standard library only; no randomness; identical input -> identical output.

Hints
-----
- Strip a leading ```` ```json ```` line and a trailing ```` ``` ```` before parsing.
- ``isinstance(x, dict)`` checks are cheap; do them all before building the dataclass.
- ``copy.deepcopy`` the messages you record, or later mutation by the caller rewrites history.

Wrong-but-tempting
------------------
- ``json.loads(raw)["name"]``: a KeyError on the first malformed reply crashes the run.
- Treating any text that contains ``{`` as JSON: prose such as "use {city}" becomes an error.
- Recording ``messages`` without copying: the caller's later appends rewrite the history.

Follow-ups
----------
- How would you mock a *streaming* model? (Yield the scripted text in chunks; streaming parsers are §42.5.)
- How do you keep scripts in sync with prompt changes? (Golden-transcript tests.)
"""
from __future__ import annotations

import copy
import json
import re
from dataclasses import dataclass, field
from typing import Callable


class ModelOutputError(ValueError):
    """Raised when model output cannot be interpreted as a tool call or final answer."""


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments: dict


@dataclass(frozen=True)
class Final:
    content: str


_FENCE = re.compile(r"^```[a-zA-Z]*\s*\n(.*?)\n?```\s*$", re.DOTALL)


def strip_code_fence(text: str) -> str:
    """Remove a single surrounding Markdown code fence, if present."""
    raise NotImplementedError("TODO")


def parse_model_output(raw: str) -> ToolCall | Final:
    raise NotImplementedError("TODO")


@dataclass
class ScriptedLLM:
    """Returns canned responses in order; records every prompt it receives."""

    responses: list[str]
    calls: list[list[dict]] = field(default_factory=list)

    def complete(self, messages: list[dict]) -> str:
        raise NotImplementedError("TODO")


Rule = tuple[str, Callable[[re.Match], str]]


@dataclass
class RuleBasedLLM:
    """First regex (searched in the last message's content) that matches decides the reply."""

    rules: list[Rule]
    default: str = '{"type": "final", "content": "I am not sure."}'
    calls: int = 0

    def complete(self, messages: list[dict]) -> str:
        raise NotImplementedError("TODO")


def main() -> None:
    print("== parse_model_output")
    samples = [
        '{"type": "final", "content": "Paris is the capital of France."}',
        '```json\n{"type": "tool_call", "id": "call_7", "name": "get_weather", '
        '"arguments": "{\\"city\\": \\"Oslo\\"}"}\n```',
        "The answer is 42.",
        '{"type": "tool_call", "arguments": {}}',
        '{"type": "tool_call", "name": "f", "arguments": [1, 2]}',
        '{"type": "final", "content": "unterminated}',
        '{"type": "dance"}',
    ]
    for s in samples:
        try:
            print("  ok  ", parse_model_output(s))
        except ModelOutputError as exc:
            print("  ERR ", exc)

    print("== ScriptedLLM")
    llm = ScriptedLLM(['{"type": "final", "content": "one"}', "two"])
    msgs = [{"role": "user", "content": "hello"}]
    print("  reply 1:", parse_model_output(llm.complete(msgs)))
    msgs.append({"role": "user", "content": "again"})
    print("  reply 2:", parse_model_output(llm.complete(msgs)))
    print("  prompts recorded:", [len(c) for c in llm.calls])
    try:
        llm.complete(msgs)
    except RuntimeError as exc:
        print("  reply 3: RuntimeError:", exc)

    print("== RuleBasedLLM")
    bot = RuleBasedLLM(rules=[
        (r"weather in (\w+)", lambda m: json.dumps(
            {"type": "tool_call", "id": "c1", "name": "get_weather",
             "arguments": {"city": m.group(1).title()}})),
        (r"\bhello\b", lambda m: '{"type": "final", "content": "Hi there!"}'),
    ])
    for q in ["What's the weather in lisbon?", "hello bot", "What is love?"]:
        out = parse_model_output(bot.complete([{"role": "user", "content": q}]))
        print(f"  {q!r:32} -> {out}")


if __name__ == "__main__":
    main()
