import json


def tool_msgs(res):
    return [json.loads(m["content"]) for m in res.messages if m["role"] == "tool"]


def test_examples(load):
    m = load("ex03_function_calling_loop")
    res = m.run_tool_loop(m.WeatherModel(), m.build_registry(), "What's the weather in Oslo?")
    assert (res.stop_reason, res.answer) == ("final", "It is 4.0 C and sleet in Oslo.")
    assert res.turns == 2 and res.tool_log == [("get_weather", {"city": "Oslo"}, True)]


def test_transcript_structure(load):
    m = load("ex03_function_calling_loop")
    res = m.run_tool_loop(m.WeatherModel(), m.build_registry(), "Is it warmer in Lisbon or Cairo?")
    assert [x["role"] for x in res.messages] == ["system", "user", "assistant", "tool",
                                                 "assistant", "tool", "assistant"]
    tools = [x for x in res.messages if x["role"] == "tool"]
    assert [t["tool_call_id"] for t in tools] == ["call_1", "call_2"]
    assert res.answer == "Cairo is warmer than Lisbon by 12.0 C."


def test_tool_exception_becomes_observation(load):
    m = load("ex03_function_calling_loop")
    res = m.run_tool_loop(m.WeatherModel(), m.build_registry(), "What's the weather in Atlantis?")
    obs = tool_msgs(res)[0]
    assert obs["ok"] is False and obs["error"].startswith("tool raised LookupError")
    assert res.stop_reason == "final" and "Atlantis" in res.answer


def test_step_limit_terminates_stubborn_model(load):
    m = load("ex03_function_calling_loop")
    res = m.run_tool_loop(m.StubbornModel(), m.build_registry(), "Weather?", max_turns=3)
    assert (res.stop_reason, res.turns, res.answer, len(res.tool_log)) == ("max_turns", 3, None, 3)


class Scripted:
    def __init__(self, replies):
        self.replies, self.n = replies, 0

    def complete(self, messages, tools):
        self.n += 1
        return self.replies[self.n - 1]


def test_malformed_and_unknown_tool_calls_do_not_crash(load):
    m = load("ex03_function_calling_loop")
    llm = Scripted([
        '{"type": "tool_call", "name": "get_weather", "arguments": {"town": "Oslo"}}',  # schema error
        '{"type": "tool_call", "id": "x", "name": "launch_rocket", "arguments": {}}',   # unknown tool
        '{"type": "tool_call", "name": ',                                               # malformed
        '{"type": "final", "content": "gave up"}',
    ])
    res = m.run_tool_loop(llm, m.build_registry(), "Weather?")
    obs = tool_msgs(res)
    assert obs[0]["error"].startswith("ToolArgumentError")
    assert obs[1]["error"].startswith("ToolNotFound")
    corrective = [x for x in res.messages if x["role"] == "user"][1]
    assert "invalid" in corrective["content"]
    assert (res.stop_reason, res.answer, res.turns) == ("final", "gave up", 4)
    assert [ok for *_, ok in res.tool_log] == [False, False]


def test_max_turns_counts_model_calls_including_invalid_replies(load):
    m = load("ex03_function_calling_loop")
    llm = Scripted(["{oops"] * 5)
    res = m.run_tool_loop(llm, m.build_registry(), "Weather?", max_turns=2)
    assert res.stop_reason == "max_turns" and llm.n == 2 and res.tool_log == []
