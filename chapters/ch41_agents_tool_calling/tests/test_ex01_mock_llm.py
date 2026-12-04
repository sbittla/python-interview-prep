import json

import pytest


def test_examples(load):
    m = load("ex01_mock_llm")
    assert m.parse_model_output('{"type": "final", "content": "hi"}') == m.Final("hi")
    raw = '```json\n{"type":"tool_call","id":"c1","name":"f","arguments":"{}"}\n```'
    assert m.parse_model_output(raw) == m.ToolCall("c1", "f", {})


def test_tool_call_variants(load):
    m = load("ex01_mock_llm")
    out = m.parse_model_output('{"type": "tool_call", "id": "c9", "name": "get_weather", '
                               '"arguments": "{\\"city\\": \\"Oslo\\"}"}')
    assert out == m.ToolCall("c9", "get_weather", {"city": "Oslo"})
    assert m.parse_model_output('{"type": "tool_call", "name": "f"}') == m.ToolCall("call_0", "f", {})
    assert m.parse_model_output('{"type":"tool_call","name":"f","arguments":"  "}').arguments == {}
    assert m.parse_model_output("  The answer is 42.  ") == m.Final("The answer is 42.")


@pytest.mark.parametrize("raw, fragment", [
    ('{"type": "tool_call", "arguments": {}}', "name"),
    ('{"type": "tool_call", "name": "", "arguments": {}}', "name"),
    ('{"type": "tool_call", "name": "f", "arguments": [1, 2]}', "arguments must be an object"),
    ('{"type": "tool_call", "name": "f", "arguments": "{bad"}', "not valid JSON"),
    ('{"type": "final", "content": "unterminated}', "invalid JSON"),
    ('{"type": "final", "content": 7}', "content"),
    ('{"type": "dance"}', "unknown type"),
    ('{"name": "f"}', "unknown type"),
])
def test_malformed_outputs_raise_typed_error(load, raw, fragment):
    m = load("ex01_mock_llm")
    with pytest.raises(m.ModelOutputError, match=fragment):
        m.parse_model_output(raw)


def test_model_output_error_is_value_error(load):
    m = load("ex01_mock_llm")
    assert issubclass(m.ModelOutputError, ValueError)


def test_scripted_llm_is_deterministic_and_records_copies(load):
    m = load("ex01_mock_llm")
    llm = m.ScriptedLLM(["a", "b"])
    msgs = [{"role": "user", "content": "x"}]
    assert llm.complete(msgs) == "a"
    msgs.append({"role": "user", "content": "y"})
    msgs[0]["content"] = "mutated"
    assert llm.complete(msgs) == "b"
    assert llm.calls[0] == [{"role": "user", "content": "x"}]  # deep copy, not a reference
    assert [len(c) for c in llm.calls] == [1, 2]
    with pytest.raises(RuntimeError, match="exhausted"):
        llm.complete(msgs)


def test_rule_based_llm(load):
    m = load("ex01_mock_llm")
    bot = m.RuleBasedLLM(rules=[
        (r"weather in (\w+)", lambda mt: json.dumps({"type": "tool_call", "id": "c", "name": "w",
                                                     "arguments": {"city": mt.group(1).title()}})),
        (r"weather", lambda mt: '{"type": "final", "content": "which city?"}'),
    ])
    first = m.parse_model_output(bot.complete([{"role": "user", "content": "WEATHER IN lima"}]))
    assert first == m.ToolCall("c", "w", {"city": "Lima"})            # first matching rule wins
    assert m.parse_model_output(bot.complete([{"role": "user", "content": "weather?"}])).content == "which city?"
    assert m.parse_model_output(bot.complete([])) == m.Final("I am not sure.")
    assert bot.calls == 3
