import pytest


def test_examples(load):
    m = load("ex11_trace_eval")
    assert m.trajectory_match(["search", "get", "get"], ["search", "get"], "in_order") is True


@pytest.mark.parametrize("actual, expected, exact, in_order, any_order", [
    (["a", "b"], ["a", "b"], True, True, True),
    (["a", "x", "b"], ["a", "b"], False, True, True),
    (["b", "a"], ["a", "b"], False, False, True),
    (["a"], ["a", "a"], False, False, False),
    ([], [], True, True, True),
    (["a"], [], False, True, True),
])
def test_trajectory_modes(load, actual, expected, exact, in_order, any_order):
    m = load("ex11_trace_eval")
    assert m.trajectory_match(actual, expected, "exact") is exact
    assert m.trajectory_match(actual, expected, "in_order") is in_order
    assert m.trajectory_match(actual, expected, "any_order") is any_order
    with pytest.raises(ValueError):
        m.trajectory_match(actual, expected, "fuzzy")


def test_trace_from_messages(load):
    m = load("ex11_trace_eval")
    msgs = [{"role": "user", "content": "q"},
            {"role": "assistant", "content": '{"type": "tool_call", "id": "a", "name": "f", "arguments": {}}'},
            {"role": "tool", "tool_call_id": "a", "name": "f", "content": '{"ok": false, "error": "x"}'},
            {"role": "assistant", "content": "{broken"},
            {"role": "assistant", "content": '{"type": "final", "content": "done"}'}]
    assert m.trace_from_messages(msgs) == [
        {"type": "tool", "name": "f", "args": {}, "ok": False}, {"type": "invalid"},
        {"type": "final", "content": "done"}]


def test_score_case_counts(load):
    m = load("ex11_trace_eval")
    trace = [{"type": "tool", "name": "w", "args": {"c": "x"}, "ok": False},
             {"type": "tool", "name": "w", "args": {"c": "x"}, "ok": False},   # repeat of a failure: not redundant
             {"type": "tool", "name": "w", "args": {"c": "X"}, "ok": True},
             {"type": "tool", "name": "w", "args": {"c": "X"}, "ok": True},    # redundant
             {"type": "invalid"},
             {"type": "final", "content": "It is 4.0 C in Oslo"}]
    case = {"question": "q", "must_contain": ["4.0", "OSLO"], "tools": ["w"], "mode": "exact"}
    assert m.score_case(trace, case) == {"success": True, "trajectory_ok": False, "model_calls": 6,
                                         "tool_calls": 4, "tool_errors": 2, "redundant": 1, "invalid": 1}


def test_no_final_answer_is_failure(load):
    m = load("ex11_trace_eval")
    s = m.score_case([{"type": "tool", "name": "w", "args": {}, "ok": True}],
                     {"question": "q", "must_contain": [], "tools": ["w"]})
    assert s["success"] is False and s["trajectory_ok"] is True and s["model_calls"] == 1


def test_evaluate_and_gate_on_real_agents(load):
    m = load("ex11_trace_eval")
    reg = m.build_registry()
    base = m.evaluate(lambda q: m.run_tool_loop(m.WeatherModel(), reg, q).messages, m.CASES)["summary"]
    cand = m.evaluate(lambda q: m.run_tool_loop(m.SloppyWeatherModel(), reg, q).messages, m.CASES)["summary"]
    assert base == {"success_rate": 1.0, "trajectory_rate": 1.0, "mean_model_calls": 2.3333,
                    "tool_error_rate": 0.0, "redundant_calls": 0}
    assert cand["success_rate"] == 1.0                       # answers alone look fine ...
    assert cand["redundant_calls"] == 2 and cand["tool_error_rate"] == 0.25
    worse = m.regressions(cand, base, tolerance=0.05)
    assert [w.split(":")[0] for w in worse] == ["trajectory_rate", "mean_model_calls",
                                                "tool_error_rate", "redundant_calls"]
    assert m.regressions(base, base) == []


def test_evaluate_empty(load):
    m = load("ex11_trace_eval")
    rep = m.evaluate(lambda q: [], [])
    assert rep["rows"] == [] and rep["summary"]["success_rate"] == 0.0
    assert rep["summary"]["tool_error_rate"] == 0.0
