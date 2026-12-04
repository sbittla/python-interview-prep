"""
Exercise 11 — Evaluating Agent Traces                               [Tier: ★ Core]
Chapter 41 · Pattern: offline eval over trajectories + regression gate · Target time: 30 min

Problem
-------
A final-answer check alone says *whether* an agent succeeded, not *how*: two agents can both
answer correctly while one makes three times the calls or recovers from errors by luck.
Score the trajectory too.

1. ``trace_from_messages(messages)`` turns an Exercise 03 transcript into events:
   ``{"type": "tool", "name", "args", "ok"}`` per tool call (``ok`` read from the tool message),
   ``{"type": "invalid"}`` per unparseable assistant reply, ``{"type": "final", "content"}``.
2. ``trajectory_match(actual, expected, mode)`` over tool-name lists: ``"exact"`` (same list),
   ``"in_order"`` (``expected`` is a subsequence of ``actual``: extra calls allowed),
   ``"any_order"`` (``expected`` is a sub-multiset of ``actual``).
3. ``score_case(trace, case)`` with ``case = {"question", "must_contain": [...], "tools": [...],
   "mode"}`` returns ``{"success", "trajectory_ok", "model_calls", "tool_calls", "tool_errors",
   "redundant", "invalid"}``. ``success``: a final answer exists and contains every
   ``must_contain`` string (case-insensitive). ``redundant``: tool calls repeating an earlier
   *successful* call with identical name and arguments. ``model_calls`` = tool calls + invalid
   replies + (1 if there is a final answer).
4. ``evaluate(run, cases)`` runs ``run(question) -> messages`` per case and returns
   ``{"rows": [...], "summary": {...}}`` with success rate, trajectory rate, mean model calls,
   tool-error rate (errors / tool calls) and total redundant calls, all rounded to 4.
   ``regressions(summary, baseline, tolerance)`` lists metrics that got worse by more than the
   tolerance (higher is better for rates; lower is better for the others).

Examples
--------
>>> trajectory_match(["search", "get", "get"], ["search", "get"], "in_order")
True

Constraints
-----------
- Deterministic: the agents are Exercise 03's loop with mock models. Each tool call here takes
  one model call (no parallel batches); Exercise 08's batches would need a separate count.

Approach ladder
---------------
1. Brute force — eyeball a few transcripts: does not scale or catch regressions.
2. Improved   — final-answer accuracy only: blind to wasted calls, lucky recoveries, unsafe
   detours (calling a write tool you did not need).
3. Optimal    — per-case answer *and* trajectory metrics, aggregated and gated against a
   baseline. O(total trace length).

Hints
-----
- Subsequence test: walk ``actual`` with an iterator and check ``all(x in it for x in expected)``.
- Map ``tool_call_id`` -> tool message to read ``ok`` for each call.

Follow-ups
----------
- Exact trajectory matching is brittle when several orders are valid; prefer ``in_order`` or
  ``any_order`` plus a cap on calls.
- Free-text answers may need an LLM judge; validate it first (→ §40.10). Harness design:
  §40.11; pipeline at scale: §43.4.
"""
from __future__ import annotations

import json
from collections import Counter

from ex01_mock_llm import Final, ModelOutputError, parse_model_output
from ex03_function_calling_loop import WeatherModel, build_registry, run_tool_loop


def trace_from_messages(messages: list[dict]) -> list[dict]:
    results = {m["tool_call_id"]: json.loads(m["content"])["ok"] for m in messages if m["role"] == "tool"}
    events = []
    for m in messages:
        if m["role"] != "assistant":
            continue
        try:
            out = parse_model_output(m["content"])
        except ModelOutputError:
            events.append({"type": "invalid"})
            continue
        if isinstance(out, Final):
            events.append({"type": "final", "content": out.content})
        else:
            events.append({"type": "tool", "name": out.name, "args": out.arguments,
                           "ok": results.get(out.id, False)})
    return events


def trajectory_match(actual: list[str], expected: list[str], mode: str) -> bool:
    if mode == "exact":
        return actual == expected
    if mode == "in_order":
        it = iter(actual)
        return all(name in it for name in expected)  # `in` consumes the iterator
    if mode == "any_order":
        return not (Counter(expected) - Counter(actual))
    raise ValueError(f"unknown mode {mode!r}")


def score_case(trace: list[dict], case: dict) -> dict:
    tools = [e for e in trace if e["type"] == "tool"]
    finals = [e["content"] for e in trace if e["type"] == "final"]
    answer = finals[-1].lower() if finals else None
    seen_ok: set[str] = set()
    redundant = 0
    for e in tools:
        key = e["name"] + json.dumps(e["args"], sort_keys=True)
        if key in seen_ok:
            redundant += 1
        if e["ok"]:
            seen_ok.add(key)
    invalid = sum(e["type"] == "invalid" for e in trace)
    return {
        "success": answer is not None and all(s.lower() in answer for s in case["must_contain"]),
        "trajectory_ok": trajectory_match([e["name"] for e in tools], case["tools"], case.get("mode", "in_order")),
        "model_calls": len(tools) + invalid + (1 if finals else 0),
        "tool_calls": len(tools),
        "tool_errors": sum(not e["ok"] for e in tools),
        "redundant": redundant,
        "invalid": invalid,
    }


def evaluate(run, cases: list[dict]) -> dict:
    rows = [{"question": c["question"], **score_case(trace_from_messages(run(c["question"])), c)}
            for c in cases]
    n = len(rows) or 1
    tool_calls = sum(r["tool_calls"] for r in rows)
    summary = {
        "success_rate": round(sum(r["success"] for r in rows) / n, 4),
        "trajectory_rate": round(sum(r["trajectory_ok"] for r in rows) / n, 4),
        "mean_model_calls": round(sum(r["model_calls"] for r in rows) / n, 4),
        "tool_error_rate": round(sum(r["tool_errors"] for r in rows) / tool_calls, 4) if tool_calls else 0.0,
        "redundant_calls": sum(r["redundant"] for r in rows),
    }
    return {"rows": rows, "summary": summary}


HIGHER_IS_BETTER = {"success_rate", "trajectory_rate"}


def regressions(summary: dict, baseline: dict, tolerance: float = 0.0) -> list[str]:
    worse = []
    for metric, base in baseline.items():
        delta = summary[metric] - base
        if (delta < -tolerance) if metric in HIGHER_IS_BETTER else (delta > tolerance):
            worse.append(f"{metric}: {base} -> {summary[metric]}")
    return worse


class SloppyWeatherModel(WeatherModel):
    """Same answers as WeatherModel, but first tries a lower-case city (fails), then repeats the
    successful lookup once before answering."""

    def complete(self, messages: list[dict], tools: list[dict]) -> str:
        tool_msgs = [json.loads(m["content"]) for m in messages if m["role"] == "tool"]
        question = messages[1]["content"]
        city = next((w.strip("?") for w in question.split()[1:] if w[0].isupper()), "Oslo")
        script = [city.lower(), city, city]  # error, success, redundant repeat
        if len(tool_msgs) < len(script) and "warmer" not in question:
            self.calls += 1
            return json.dumps({"type": "tool_call", "id": f"s{len(tool_msgs)}", "name": "get_weather",
                               "arguments": {"city": script[len(tool_msgs)]}})
        if "warmer" not in question:  # answer from the last (successful) result
            r = tool_msgs[-1]["result"]
            return json.dumps({"type": "final", "content": f"It is {r['temp_c']} C and {r['conditions']} in {r['city']}."})
        return super().complete(messages, tools)


CASES = [
    {"question": "What's the weather in Oslo?", "must_contain": ["4.0", "Oslo"], "tools": ["get_weather"]},
    {"question": "Is it warmer in Lisbon or Cairo?", "must_contain": ["Cairo is warmer"],
     "tools": ["get_weather", "get_weather"], "mode": "exact"},
    {"question": "What's the weather in Lisbon?", "must_contain": ["19.0"], "tools": ["get_weather"],
     "mode": "exact"},
]


def main() -> None:
    print("== trajectory_match")
    for actual, expected in [(["a", "b", "b"], ["a", "b"]), (["b", "a"], ["a", "b"])]:
        print(f"   actual={actual} expected={expected} ->",
              {m: trajectory_match(actual, expected, m) for m in ("exact", "in_order", "any_order")})
    registry = build_registry()
    reports = {}
    for label, model_cls in [("baseline", WeatherModel), ("candidate", SloppyWeatherModel)]:
        report = evaluate(lambda q: run_tool_loop(model_cls(), registry, q).messages, CASES)
        reports[label] = report
        print(f"== {label}")
        for r in report["rows"]:
            print(f"   {r['question'][:32]:32} success={r['success']!s:5} traj={r['trajectory_ok']!s:5} "
                  f"calls={r['model_calls']} errors={r['tool_errors']} redundant={r['redundant']}")
        print("   summary:", report["summary"])
    print("== gate (tolerance 0.05)")
    print("  ", regressions(reports["candidate"]["summary"], reports["baseline"]["summary"], 0.05))


if __name__ == "__main__":
    main()
