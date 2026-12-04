import json
import threading

import pytest


def test_examples(load):
    m = load("ex08_parallel_calls_budget")
    assert m.parse_turn('{"type": "tool_call", "id": "a", "name": "f", "arguments": {}}') == \
        [m.ToolCall("a", "f", {})]
    assert m.parse_turn('{"type": "final", "content": "done"}') == m.Final("done")


def test_parse_batch(load):
    m = load("ex08_parallel_calls_budget")
    raw = json.dumps({"type": "tool_calls", "calls": [
        {"id": "a", "name": "f", "arguments": {"x": 1}}, {"id": "b", "name": "g", "arguments": "{}"}]})
    assert m.parse_turn(raw) == [m.ToolCall("a", "f", {"x": 1}), m.ToolCall("b", "g", {})]


@pytest.mark.parametrize("calls", [
    [], "nope", [1], [{"id": "a", "arguments": {}}],
    [{"id": "a", "name": "f"}, {"id": "a", "name": "g"}],
])
def test_parse_batch_errors(load, calls):
    m = load("ex08_parallel_calls_budget")
    with pytest.raises(m.ModelOutputError):
        m.parse_turn(json.dumps({"type": "tool_calls", "calls": calls}))
    with pytest.raises(m.ModelOutputError):
        m.parse_turn('{"type": "tool_calls", "calls": [')


def test_results_in_call_order_and_isolated(load):
    m = load("ex08_parallel_calls_budget")
    calls = [m.ToolCall("c1", "get_weather", {"city": "Cairo"}),
             m.ToolCall("c2", "get_weather", {"city": "Atlantis"}),
             m.ToolCall("c3", "nope", {}),
             m.ToolCall("c4", "get_weather", {"town": "Oslo"}),
             m.ToolCall("c5", "get_weather", {"city": "Oslo"})]
    out = m.run_calls_parallel(calls, m.build_registry())
    assert [o["tool_call_id"] for o in out] == ["c1", "c2", "c3", "c4", "c5"]
    payloads = [json.loads(o["content"]) for o in out]
    assert [p["ok"] for p in payloads] == [True, False, False, False, True]
    assert "LookupError" in payloads[1]["error"] and "ToolNotFound" in payloads[2]["error"]
    assert "ToolArgumentError" in payloads[3]["error"]


def test_calls_really_run_concurrently_and_order_survives(load):
    m = load("ex08_parallel_calls_budget")
    barrier = threading.Barrier(2, timeout=5)   # sequential execution would break the barrier
    finished = []

    def first(x: int) -> int:
        """Waits for its sibling, then finishes last."""
        barrier.wait()
        done.wait(5)
        finished.append("first")
        return x

    done = threading.Event()

    def second(x: int) -> int:
        """Waits for its sibling, finishes first."""
        barrier.wait()
        finished.append("second")
        done.set()
        return x * 10

    reg = m.ToolRegistry()
    reg.register(first)
    reg.register(second)
    out = m.run_calls_parallel([m.ToolCall("a", "first", {"x": 1}), m.ToolCall("b", "second", {"x": 2})], reg)
    assert finished == ["second", "first"]                       # completion order
    assert [json.loads(o["content"])["result"] for o in out] == [1, 20]   # call order


def test_fan_out_agent(load):
    m = load("ex08_parallel_calls_budget")
    res = m.run_agent(m.FanOutModel(), m.build_registry(), "Compare Oslo, Lisbon and Cairo?", m.Budget())
    assert res.stop_reason == "final" and res.answer.startswith("Cairo is warmest")
    assert (res.budget.model_calls, res.budget.tool_calls) == (2, 3)


@pytest.mark.parametrize("model, budget, reason, model_calls, tool_calls", [
    ("GreedyModel", dict(max_tool_calls=10), "budget:tool_calls", 3, 8),
    ("GreedyModel", dict(max_tool_calls=4, max_model_calls=10), "budget:tool_calls", 2, 4),
    ("ChattyModel", dict(max_tokens=600), "budget:tokens", 2, 0),
    ("ChattyModel", dict(max_model_calls=2), "budget:model_calls", 2, 0),
])
def test_budgets_stop_the_run(load, model, budget, reason, model_calls, tool_calls):
    m = load("ex08_parallel_calls_budget")
    b = m.Budget(**budget)
    res = m.run_agent(getattr(m, model)(), m.build_registry(), "Weather?", b)
    assert (res.stop_reason, b.model_calls, b.tool_calls) == (reason, model_calls, tool_calls)
    assert b.tool_calls <= b.max_tool_calls
    assert b.tokens <= b.max_tokens  # holds here; in general it may overshoot by one completion
    assert b.model_calls <= b.max_model_calls and res.answer is None


def test_token_budget_is_checked_before_the_call(load):
    m = load("ex08_parallel_calls_budget")
    calls = []

    class Spy:
        def complete(self, messages, tools):
            calls.append(1)
            return '{"type": "final", "content": "x"}'

    res = m.run_agent(Spy(), m.build_registry(), "Weather?", m.Budget(max_tokens=5))
    assert res.stop_reason == "budget:tokens" and calls == []
