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

Approach ladder
---------------
1. Brute force — one step per model call (ReAct): n + 1 model calls for n steps, every step
   re-sends the whole scratchpad, and the plan is never visible as a whole.
2. Improved   — plan once and execute blindly: 1 model call, but a bad tool name or forward
   reference fails mid-way, possibly after side effects already happened.
3. Optimal    — plan once, validate statically (O(steps + args)), then execute; on failure
   replan with the error: 1 to 1 + max_replans model calls. The validated plan can also be shown
   to a human for approval before any side effect.

Hints
-----
- Track ``seen`` ids while scanning steps in order; a reference is valid only if already seen.
- ``re.findall(r"\\{(s\\w+)\\}", text)`` finds the references in a string.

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
    if not isinstance(plan, dict) or not isinstance(plan.get("steps"), list) or not plan["steps"]:
        return ["plan must be an object with a non-empty 'steps' list"]
    steps = plan["steps"]
    errors = [f"plan has {len(steps)} steps; the limit is {max_steps}"] if len(steps) > max_steps else []
    seen: set[str] = set()
    for i, step in enumerate(steps, 1):
        if not isinstance(step, dict):
            errors.append(f"step {i}: must be an object")
            continue
        sid = step.get("id")
        label = sid if isinstance(sid, str) and sid else f"step {i}"
        if not isinstance(sid, str) or not sid:
            errors.append(f"{label}: missing id")
        elif sid in seen:
            errors.append(f"{label}: duplicate id")
        if step.get("tool") not in tools:
            errors.append(f"{label}: unknown tool {step.get('tool')!r}")
        args = step.get("args", {})
        if not isinstance(args, dict):
            errors.append(f"{label}: args must be an object")
        else:
            for ref in _refs(args):
                if ref not in seen:
                    errors.append(f"{label}: reference {{{ref}}} is not an earlier step")
        if isinstance(sid, str) and sid:
            seen.add(sid)
    return errors


def _substitute(value, results: dict):
    if isinstance(value, str):
        whole = _REF.fullmatch(value)
        if whole:
            return results[whole.group(1)]  # keep the result's type
        return _REF.sub(lambda m: str(results[m.group(1)]), value)
    if isinstance(value, list):
        return [_substitute(v, results) for v in value]
    if isinstance(value, dict):
        return {k: _substitute(v, results) for k, v in value.items()}
    return value


@dataclass
class ExecResult:
    ok: bool
    results: dict = field(default_factory=dict)
    failed_step: str | None = None
    error: str = ""


def execute_plan(plan: dict, tools: dict[str, Callable]) -> ExecResult:
    results: dict = {}
    for step in plan["steps"]:
        try:
            args = _substitute(step.get("args", {}), results)
            results[step["id"]] = tools[step["tool"]](**args)
        except Exception as exc:  # noqa: BLE001 - reported to the planner
            return ExecResult(False, results, step["id"], f"{type(exc).__name__}: {exc}")
    return ExecResult(True, results)


@dataclass
class PlanRun:
    ok: bool
    answer: object = None
    plans_tried: int = 0
    log: list[str] = field(default_factory=list)


def plan_and_execute(planner, tools: dict[str, Callable], task: str, max_replans: int = 1) -> PlanRun:
    messages = [{"role": "system", "content": f"Plan with tools {sorted(tools)}. Reply with JSON "
                 '{"steps": [{"id", "tool", "args"}]}; "{sK}" refers to step sK\'s result.'},
                {"role": "user", "content": task}]
    run = PlanRun(False)
    for _ in range(1 + max_replans):
        run.plans_tried += 1
        reply = planner.complete(messages)
        messages.append({"role": "assistant", "content": reply})
        try:
            plan = extract_json(reply)
        except ValueError as exc:
            problems = [str(exc)]
        else:
            problems = validate_plan(plan, tools)
        if not problems:
            ex = execute_plan(plan, tools)
            if ex.ok:
                run.ok, run.answer = True, ex.results[plan["steps"][-1]["id"]]
                run.log.append(f"plan {run.plans_tried}: ok, results={ex.results}")
                return run
            problems = [f"step {ex.failed_step} failed: {ex.error}"]
        run.log.append(f"plan {run.plans_tried}: {problems}")
        messages.append({"role": "user", "content": "The plan failed:\n- " + "\n- ".join(problems)
                         + "\nReply with a corrected plan."})
    return run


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
