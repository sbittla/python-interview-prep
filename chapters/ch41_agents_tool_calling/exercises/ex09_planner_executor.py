"""
Exercise 09 — Planner / Executor: Validate the Plan Before Acting   [Tier: ◆ Extended]
Chapter 41 · Pattern: plan as data + static checks + replan on failure · Target time: 35 min

Problem
-------
A ReAct loop (Exercise 04) spends one model call per step. A *planner/executor* agent asks the
model once for the whole plan, checks it, then runs it with plain code. A plan is JSON::

    {"steps": [{"id": "s1", "tool": "lookup", "args": {"key": "price:widget"}},
               {"id": "s2", "tool": "multiply", "args": {"a": "{s1}", "b": 3}}]}

A string argument that is exactly ``"{sK}"`` is replaced by step ``sK``'s result (keeping its
type); ``{sK}`` inside a longer string is replaced by ``str(result)``.

1. ``validate_plan(plan, tools, max_steps=6)`` returns every problem as a string: not an object
   with a non-empty ``steps`` list, too many steps, duplicate or missing ids, unknown tools,
   ``args`` not an object, and references to an unknown step or to a step that does not come
   *earlier* (forward references and self-references would need results that do not exist yet).
2. ``execute_plan(plan, tools)`` runs the steps in order and returns
   ``ExecResult(ok, results, failed_step, error)``; it stops at the first exception.
3. ``plan_and_execute(planner, tools, task, max_replans=1)``: ask ``planner.complete(messages)``
   for a plan; if parsing, validation or execution fails, tell the planner what went wrong and
   ask again, at most ``max_replans`` times. Return ``PlanRun(ok, answer, plans_tried, log)``
   where ``answer`` is the last step's result.

Examples
--------
>>> validate_plan({"steps": [{"id": "s1", "tool": "lookup", "args": {"key": "{s2}"}}]}, TOOLS)
['s1: reference {s2} is not an earlier step']

Constraints
-----------
- Tools are ``fn(**args)``; standard library only; deterministic.

Hints
-----
- Track ``seen`` ids while scanning steps in order; a reference is valid only if already seen.
- ``re.findall(r"\\{(s\\w+)\\}", text)`` finds the references in a string.

Wrong-but-tempting
------------------
- Executing before validating: side effects happen before an unknown tool is found.
- Allowing a reference to any step id: forward references have no result yet.
- Always substituting with ``str()``: ``"{s1}"`` becomes "4.5" and arithmetic tools get strings.

Follow-ups
----------
- When is ReAct better? When each step depends on what the previous observation *said*
  (exploration); plans suit tasks whose structure is known up front.
- Independent steps (no references between them) can run in parallel (Exercise 08).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Callable

from ex01_mock_llm import ScriptedLLM
from ex06_structured_output import extract_json

_REF = re.compile(r"\{(s\w+)\}")


def _refs(value) -> list[str]:
    if isinstance(value, str):
        return _REF.findall(value)
    if isinstance(value, list):
        return [r for v in value for r in _refs(v)]
    if isinstance(value, dict):
        return [r for v in value.values() for r in _refs(v)]
    return []


def validate_plan(plan, tools: dict[str, Callable], max_steps: int = 6) -> list[str]:
    raise NotImplementedError("TODO")


def _substitute(value, results: dict):
    raise NotImplementedError("TODO")


@dataclass
class ExecResult:
    ok: bool
    results: dict = field(default_factory=dict)
    failed_step: str | None = None
    error: str = ""


def execute_plan(plan: dict, tools: dict[str, Callable]) -> ExecResult:
    raise NotImplementedError("TODO")


@dataclass
class PlanRun:
    ok: bool
    answer: object = None
    plans_tried: int = 0
    log: list[str] = field(default_factory=list)


def plan_and_execute(planner, tools: dict[str, Callable], task: str, max_replans: int = 1) -> PlanRun:
    raise NotImplementedError("TODO")


# ---- demo tools ---------------------------------------------------------------------------
PRICES = {"price:widget": 4.5, "price:gadget": 12.0}


def lookup(key: str) -> float:
    if key not in PRICES:
        raise KeyError(f"no such key {key!r}; known: {sorted(PRICES)}")
    return PRICES[key]


def multiply(a: float, b: float) -> float:
    return round(a * b, 2)


def add(a: float, b: float) -> float:
    return round(a + b, 2)


def report(text: str) -> str:
    return text


TOOLS = {"lookup": lookup, "multiply": multiply, "add": add, "report": report}


def step(sid: str, tool: str, **args) -> dict:
    return {"id": sid, "tool": tool, "args": args}


def main() -> None:
    print("== validate_plan")
    bad = {"steps": [step("s1", "lookup", key="{s2}"), step("s2", "fetch", url="x"),
                     step("s2", "add", a="{s1}", b="{s9}")]}
    for e in validate_plan(bad, TOOLS):
        print("  ", e)
    print("  ", validate_plan({"steps": []}, TOOLS))

    good = {"steps": [step("s1", "lookup", key="price:widget"),
                      step("s2", "multiply", a="{s1}", b=3),
                      step("s3", "lookup", key="price:gadget"),
                      step("s4", "add", a="{s2}", b="{s3}"),
                      step("s5", "report", text="3 widgets + 1 gadget = {s4}")]}
    print("== execute_plan")
    print("  ", execute_plan(good, TOOLS))

    print("== plan, fail, replan")
    first = {"steps": [step("s1", "lookup", key="widget"), step("s2", "multiply", a="{s1}", b=3)]}
    fixed = {"steps": [step("s1", "lookup", key="price:widget"), step("s2", "multiply", a="{s1}", b=3)]}
    planner = ScriptedLLM([json.dumps(first), json.dumps(fixed)])
    run = plan_and_execute(planner, TOOLS, "What do 3 widgets cost?")
    print(f"   ok={run.ok} answer={run.answer} plans_tried={run.plans_tried} model_calls={len(planner.calls)}")
    for line in run.log:
        print("  ", line)

    print("== gives up after max_replans")
    planner = ScriptedLLM(["I would look up the price first.",
                           json.dumps({"steps": [step("s1", "search", q="widget")]})])
    run = plan_and_execute(planner, TOOLS, "What do 3 widgets cost?")
    print(f"   ok={run.ok} plans_tried={run.plans_tried}")
    for line in run.log:
        print("  ", line)


if __name__ == "__main__":
    main()
