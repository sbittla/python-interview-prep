import json

import pytest


def test_examples(load):
    m = load("ex09_planner_executor")
    plan = {"steps": [{"id": "s1", "tool": "lookup", "args": {"key": "{s2}"}}]}
    assert m.validate_plan(plan, m.TOOLS) == ["s1: reference {s2} is not an earlier step"]


@pytest.mark.parametrize("plan, fragment", [
    ({}, "non-empty 'steps'"), ({"steps": []}, "non-empty 'steps'"), ([], "non-empty 'steps'"),
    ({"steps": ["s1"]}, "must be an object"),
    ({"steps": [{"tool": "add", "args": {}}]}, "missing id"),
    ({"steps": [{"id": "s1", "tool": "add", "args": [1]}]}, "args must be an object"),
    ({"steps": [{"id": "s1", "tool": "rm_rf", "args": {}}]}, "unknown tool 'rm_rf'"),
    ({"steps": [{"id": "s1", "tool": "add", "args": {"a": "{s1}", "b": 1}}]}, "not an earlier step"),
    ({"steps": [{"id": "s1", "tool": "add", "args": {}}, {"id": "s1", "tool": "add", "args": {}}]},
     "duplicate id"),
    ({"steps": [{"id": f"s{i}", "tool": "add", "args": {}} for i in range(7)]}, "limit is 6"),
])
def test_validation_errors(load, plan, fragment):
    m = load("ex09_planner_executor")
    errors = m.validate_plan(plan, m.TOOLS)
    assert any(fragment in e for e in errors), errors


def test_nested_references_are_checked(load):
    m = load("ex09_planner_executor")
    plan = {"steps": [m.step("s1", "report", text={"inner": ["{s7}"]})]}
    assert m.validate_plan(plan, m.TOOLS) == ["s1: reference {s7} is not an earlier step"]


def test_execute_substitutes_with_types(load):
    m = load("ex09_planner_executor")
    plan = {"steps": [m.step("s1", "lookup", key="price:widget"), m.step("s2", "multiply", a="{s1}", b=3),
                      m.step("s3", "report", text="total={s2}")]}
    assert m.validate_plan(plan, m.TOOLS) == []
    ex = m.execute_plan(plan, m.TOOLS)
    assert ex.ok and ex.results == {"s1": 4.5, "s2": 13.5, "s3": "total=13.5"}


def test_execute_stops_at_first_failure(load):
    m = load("ex09_planner_executor")
    calls = []
    tools = {**m.TOOLS, "report": lambda text: calls.append(text) or text}
    plan = {"steps": [m.step("s1", "lookup", key="nope"), m.step("s2", "report", text="{s1}")]}
    ex = m.execute_plan(plan, tools)
    assert (ex.ok, ex.failed_step, ex.results) == (False, "s1", {})
    assert ex.error.startswith("KeyError") and calls == []   # later side effects never ran


def test_replan_after_execution_failure(load):
    m = load("ex09_planner_executor")
    bad = {"steps": [m.step("s1", "lookup", key="widget")]}
    good = {"steps": [m.step("s1", "lookup", key="price:gadget"), m.step("s2", "add", a="{s1}", b=1)]}
    planner = m.ScriptedLLM([json.dumps(bad), "Here you go:\n" + json.dumps(good)])
    run = m.plan_and_execute(planner, m.TOOLS, "gadget price plus one")
    assert (run.ok, run.answer, run.plans_tried) == (True, 13.0, 2)
    feedback = planner.calls[1][-1]["content"]
    assert "step s1 failed" in feedback and "price:widget" in feedback


def test_gives_up_after_max_replans(load):
    m = load("ex09_planner_executor")
    planner = m.ScriptedLLM(["no plan", "still no plan", "never asked"])
    run = m.plan_and_execute(planner, m.TOOLS, "x", max_replans=1)
    assert (run.ok, run.plans_tried, len(planner.calls)) == (False, 2, 2)
    invalid = m.ScriptedLLM([json.dumps({"steps": [m.step("s1", "search", q="x")]})])
    run = m.plan_and_execute(invalid, m.TOOLS, "x", max_replans=0)
    assert not run.ok and "unknown tool 'search'" in run.log[0]
