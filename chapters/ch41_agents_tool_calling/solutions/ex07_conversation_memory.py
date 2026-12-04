"""
Exercise 07 — Conversation Memory: Budgeted Trimming and Durable State   [Tier: ★ Core]
Chapter 41 · Pattern: pinned + sliding window over atomic units + summary · Target time: 30 min

Problem
-------
A chat model is stateless: every call resends the transcript. Long conversations overflow the
context window and cost grows with every turn. Messages look like::

    {"role": "system" | "user" | "assistant" | "tool", "content": str}
    assistant messages may carry "tool_calls": [{"id": "c1", "name": ..., "arguments": {...}}]
    tool messages carry "tool_call_id": "c1"

1. ``count_tokens(msg)``: words in ``content`` + 4 per message (a stand-in for a real tokenizer,
   → §38.3). ``total_tokens(messages)`` sums it.
2. ``split_exchanges(messages)``: return ``(system, exchanges)`` where ``system`` is the leading
   system message (or ``None``) and each exchange is a user message plus everything up to the
   next user message. An exchange is the unit you drop: it never separates a tool call from its
   result, and the kept history always starts with a user message.
3. ``trim_history(messages, budget)``: keep the system message and the newest exchange always;
   drop the *oldest* exchanges until the total fits. When anything was dropped, insert one
   system message right after the system prompt, built by ``summarize(dropped)``:
   ``"Summary of 2 earlier exchange(s); tools used: get_weather x2; last question: ..."``.
   Its size is bounded (it does not list every question), and it counts toward the budget; if
   even the summary does not fit next to the newest exchange, omit it. If the pinned part alone exceeds the budget raise ``ValueError``.
   Return ``(kept_messages, dropped_count)``.
4. ``sliding_window(messages, n)`` (the tempting rung) keeps the last ``n`` messages;
   ``orphan_results(messages)`` lists ``tool_call_id``s whose call is not in the history.
5. ``AgentMemory``: durable facts (``remember(key, value)``) rendered, sorted, into the system
   prompt on every call — they survive trimming because they are not part of the transcript.

Examples
--------
>>> count_tokens({"role": "user", "content": "hi there"})
6

Constraints
-----------
- Never mutate the caller's list. Deterministic output.

Approach ladder
---------------
1. Brute force — resend everything: per-call tokens grow linearly with turns, so the total sent
   over T turns grows as O(T^2) until the window overflows.
2. Improved   — last-N messages: O(1) to compute, but it drops the system prompt and can keep a
   tool result whose call was cut (an orphan, which APIs commonly reject).
3. Optimal    — pin the system prompt, drop whole oldest exchanges, add a short summary:
   O(n) per call for n messages; cost per call is bounded by the budget.

Hints
-----
- Compute exchange sizes once, then drop from the front while ``pinned + rest > budget``.
- The summary changes as you drop more, so recompute it inside the loop.
- A summary that lists every dropped question grows without bound and soon stops fitting.

Follow-ups
----------
- Summaries made by an LLM cost a call and can lose details; keep identifiers (order ids) in
  durable state, not only in the summary.
- Long-term memory across sessions is retrieval: embed past facts and fetch the relevant ones
  (→ §40.1) instead of pasting them all.
"""
from __future__ import annotations

import copy


def count_tokens(msg: dict) -> int:
    return len(str(msg.get("content", "")).split()) + 4


def total_tokens(messages: list[dict]) -> int:
    return sum(count_tokens(m) for m in messages)


def split_exchanges(messages: list[dict]) -> tuple[dict | None, list[list[dict]]]:
    system = messages[0] if messages and messages[0]["role"] == "system" else None
    exchanges: list[list[dict]] = []
    for m in messages[1 if system else 0:]:
        if m["role"] == "user" or not exchanges:
            exchanges.append([])
        exchanges[-1].append(m)
    return system, exchanges


def summarize(dropped: list[list[dict]]) -> dict:
    questions = [m["content"] for ex in dropped for m in ex if m["role"] == "user"] or ["none"]
    calls: dict[str, int] = {}
    for ex in dropped:
        for m in ex:
            for c in m.get("tool_calls", []):
                calls[c["name"]] = calls.get(c["name"], 0) + 1
    tools = ", ".join(f"{n} x{k}" for n, k in sorted(calls.items())) or "none"
    return {"role": "system",
            "content": f"Summary of {len(dropped)} earlier exchange(s); tools used: {tools}; "
                       f"last question: {questions[-1]}"}


def trim_history(messages: list[dict], budget: int) -> tuple[list[dict], int]:
    system, exchanges = split_exchanges(copy.deepcopy(messages))
    if not exchanges:
        return copy.deepcopy(messages), 0
    head = [system] if system else []
    sizes = [total_tokens(ex) for ex in exchanges]
    if total_tokens(head) + sizes[-1] > budget:
        raise ValueError("system prompt + newest exchange exceed the budget")
    drop, summary = 0, []
    rest = sum(sizes)
    while total_tokens(head) + total_tokens(summary) + rest > budget:
        if drop == len(exchanges) - 1:  # only the newest is left, and the summary does not fit
            summary = []
            break
        rest -= sizes[drop]
        drop += 1
        summary = [summarize(exchanges[:drop])]
    kept = head + summary + [m for ex in exchanges[drop:] for m in ex]
    return kept, drop


def sliding_window(messages: list[dict], n: int) -> list[dict]:
    return copy.deepcopy(messages[-n:]) if n > 0 else []


def orphan_results(messages: list[dict]) -> list[str]:
    seen: set[str] = set()
    orphans = []
    for m in messages:
        seen.update(c["id"] for c in m.get("tool_calls", []))
        if m["role"] == "tool" and m["tool_call_id"] not in seen:
            orphans.append(m["tool_call_id"])
    return orphans


class AgentMemory:
    """Durable state kept outside the transcript and re-rendered into every system prompt."""

    def __init__(self, base_prompt: str) -> None:
        self.base_prompt, self.facts = base_prompt, {}

    def remember(self, key: str, value: str) -> None:
        self.facts[key] = value

    def system_message(self) -> dict:
        facts = "; ".join(f"{k}={v}" for k, v in sorted(self.facts.items()))
        return {"role": "system", "content": self.base_prompt + (f" Known facts: {facts}." if facts else "")}


def demo_conversation(turns: int) -> list[dict]:
    msgs = [{"role": "system", "content": "You are a travel assistant. Be brief and cite tools."}]
    cities = ["Oslo", "Lisbon", "Cairo", "Lima", "Quito", "Perth"]
    for i in range(turns):
        city = cities[i % len(cities)]
        msgs += [
            {"role": "user", "content": f"What is the weather in {city} this week?"},
            {"role": "assistant", "content": "", "tool_calls": [
                {"id": f"c{i}", "name": "get_weather", "arguments": {"city": city}}]},
            {"role": "tool", "tool_call_id": f"c{i}", "content": f"{city}: 18 C, light wind, dry"},
            {"role": "assistant", "content": f"{city} will be dry and about 18 C all week."},
        ]
    return msgs


def main() -> None:
    print("== cost of resending everything vs trimming (budget 90)")
    full_total = trimmed_total = 0
    for t in range(1, 7):
        msgs = demo_conversation(t)
        kept, dropped = trim_history(msgs, budget=90)
        full_total += total_tokens(msgs)
        trimmed_total += total_tokens(kept)
        print(f"  turn {t}: full={total_tokens(msgs):3} trimmed={total_tokens(kept):3} "
              f"dropped_exchanges={dropped}")
    print(f"  tokens sent over 6 turns: full={full_total} trimmed={trimmed_total}")

    msgs = demo_conversation(4)
    print("== last-N window (n=6) on a 4-turn conversation")
    window = sliding_window(msgs, 6)
    print(f"  roles={[m['role'] for m in window]}")
    print(f"  system prompt kept: {window[0]['role'] == 'system'}; orphans: {orphan_results(window)}")
    print("== exchange-aware trim (budget 80)")
    kept, dropped = trim_history(msgs, 80)
    print(f"  roles={[m['role'] for m in kept]} dropped={dropped} tokens={total_tokens(kept)}")
    print(f"  {kept[1]['content']}")
    print(f"  orphans: {orphan_results(kept)}; caller's list unchanged: {len(msgs) == 17}")
    try:
        trim_history(msgs, 20)
    except ValueError as exc:
        print(f"  budget 20 -> ValueError: {exc}")

    print("== durable facts survive trimming")
    mem = AgentMemory("You are a travel assistant.")
    mem.remember("home_city", "Oslo")
    mem.remember("units", "celsius")
    print(f"  {mem.system_message()['content']}")


if __name__ == "__main__":
    main()
