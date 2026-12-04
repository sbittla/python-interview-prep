import json

import pytest


def test_examples(load):
    m = load("ex05_tool_errors_retries")
    assert (m.classify(TimeoutError()), m.classify(ValueError()), m.classify(ZeroDivisionError())) == \
        ("transient", "invalid_input", "internal")


@pytest.mark.parametrize("exc, kind", [
    (ConnectionError(), "transient"), (ConnectionResetError(), "transient"),
    (KeyError("k"), "invalid_input"), (TypeError(), "invalid_input"),
    (RuntimeError(), "internal"),
])
def test_classify(load, exc, kind):
    m = load("ex05_tool_errors_retries")
    assert m.classify(exc) == kind
    assert m.classify(m.TransientToolError()) == "transient"


def test_backoff_with_injected_sleep(load):
    m = load("ex05_tool_errors_retries")
    slept = []
    tool = m.FlakyRates(fail_times=2)
    out = m.execute_with_retries(tool, {"currency": "EUR"}, max_attempts=4, sleep=slept.append)
    assert (out.ok, out.result, out.attempts, tool.calls) == (True, 0.92, 3, 3)
    assert slept == [0.5, 1.0]  # recorded, never actually slept


def test_backoff_is_capped_and_bounded(load):
    m = load("ex05_tool_errors_retries")
    slept = []
    tool = m.FlakyRates(fail_times=100)
    out = m.execute_with_retries(tool, {"currency": "EUR"}, max_attempts=6, base_delay=1.0,
                                 max_delay=5.0, sleep=slept.append)
    assert slept == [1.0, 2.0, 4.0, 5.0, 5.0]   # no sleep after the final attempt
    assert (out.ok, out.error_type, out.attempts, tool.calls) == (False, "transient", 6, 6)


def test_no_retry_for_invalid_or_internal(load):
    m = load("ex05_tool_errors_retries")
    slept = []
    bad = m.execute_with_retries(m.convert, {"amount": 5, "currency": "JPY"}, sleep=slept.append)
    bug = m.execute_with_retries(m.buggy_tool, {"x": 1}, sleep=slept.append)
    assert (bad.attempts, bad.error_type, bug.attempts, bug.error_type) == (1, "invalid_input", 1, "internal")
    assert slept == []
    with pytest.raises(ValueError):
        m.execute_with_retries(m.convert, {}, max_attempts=0)


def test_observation_does_not_leak_internal_details(load):
    m = load("ex05_tool_errors_retries")
    obs = json.loads(m.to_observation(m.execute_with_retries(m.buggy_tool, {"x": 1})))
    assert obs["ok"] is False and "hunter2" not in json.dumps(obs)
    good = json.loads(m.to_observation(m.ToolOutcome(True, 3, attempts=1)))
    assert good == {"ok": True, "result": 3}
    bad = json.loads(m.to_observation(m.execute_with_retries(m.convert, {"amount": 1, "currency": "JPY"})))
    assert "JPY" in bad["error"]["message"] and bad["error"]["type"] == "invalid_input"


def test_wrong_argument_names_are_invalid_input(load):
    m = load("ex05_tool_errors_retries")
    out = m.execute_with_retries(m.convert, {"amt": 1, "currency": "EUR"})
    assert out.error_type == "invalid_input" and out.attempts == 1


def test_self_correcting_agent_and_unknown_tool(load):
    m = load("ex05_tool_errors_retries")
    answer, messages = m.run_agent(m.SelfCorrectingModel(), {"convert": m.convert}, "100 USD in EUR?")
    assert answer == "100 USD is 92.0 EUR." and len(messages) == 5

    class Confused:
        def complete(self, messages):
            if len(messages) == 1:
                return {"tool": "teleport", "args": {}}
            return {"final": json.loads(messages[-1]["content"])["error"]["message"]}

    answer, _ = m.run_agent(Confused(), {"convert": m.convert}, "?")
    assert "unknown tool 'teleport'" in answer
