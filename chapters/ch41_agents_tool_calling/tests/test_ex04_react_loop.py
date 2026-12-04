import pytest

Q = "What is the combined population of Lisbon and Porto?"


def test_examples(load):
    m = load("ex04_react_loop")
    assert m.parse_react("Thought: easy\nFinal Answer: 4") == ("final", "4")
    assert m.parse_react("Thought: look it up\nAction: lookup[Oslo]") == ("action", "lookup", "Oslo")


def test_parse_order_and_errors(load):
    m = load("ex04_react_loop")
    assert m.parse_react("Action: lookup[x]\nObservation: 1\nFinal Answer: 1")[0] == "action"
    assert m.parse_react("Final Answer: 2\nAction: lookup[x]") == ("final", "2")
    with pytest.raises(m.ReactParseError):
        m.parse_react("I think it is big.")
    with pytest.raises(m.ReactParseError):
        m.parse_react("Action: lookup x")  # no brackets


def test_happy_path_ignores_hallucinated_observation(load):
    m = load("ex04_react_loop")
    llm = m.Scripted(["Thought: a\nAction: lookup[population of Lisbon]\nObservation: 999",
                      "Thought: b\nAction: lookup[population of Porto]",
                      "Thought: c\nAction: calculate[545000 + 232000]",
                      "Final Answer: 777000"])
    res = m.run_react(llm, {"lookup": m.lookup, "calculate": m.calculate}, Q)
    assert (res.answer, res.stop_reason, res.steps) == ("777000", "final_answer", 4)
    assert "Observation: 545000" in res.scratchpad and "Observation: 999" not in res.scratchpad
    assert "Observation: 545000" in llm.prompts[1]  # observations are fed back into the prompt


def test_error_recovery(load):
    m = load("ex04_react_loop")
    llm = m.Scripted(["Action: lookup[Lisbon]", "Action: nope[x]",
                      "Action: lookup[population of Lisbon]", "Final Answer: 545000"])
    res = m.run_react(llm, {"lookup": m.lookup}, Q)
    errors = [s for s in res.scratchpad if s.startswith("Observation: error")]
    assert len(errors) == 2 and "unknown tool 'nope'" in errors[1]
    assert res.stop_reason == "final_answer" and res.answer == "545000"


@pytest.mark.parametrize("replies, max_steps, reason, steps", [
    (["Action: lookup[population of Porto]"] * 2, 5, "repeated_action", 2),
    (["blah", "blah again"], 5, "parse_errors", 2),
    ([f"Action: calculate[{i} + 1]" for i in range(10)], 3, "max_steps", 3),
    (["blah", "Action: calculate[1 + 1]", "blah", "Final Answer: 2"], 5, "final_answer", 4),
])
def test_stop_conditions(load, replies, max_steps, reason, steps):
    m = load("ex04_react_loop")
    res = m.run_react(m.Scripted(replies), {"lookup": m.lookup, "calculate": m.calculate}, Q, max_steps)
    assert (res.stop_reason, res.steps) == (reason, steps)
    if reason != "final_answer":
        assert res.answer is None


def test_calculator_is_safe(load):
    m = load("ex04_react_loop")
    assert m.calculate("-(2 + 3) * 4") == "-20" and m.calculate("7 / 2") == "3.5"
    for bad in ['__import__("os")', "2 ** 10", "x + 1", "1 +", "[1]"]:
        with pytest.raises(ValueError):
            m.calculate(bad)
    with pytest.raises(ZeroDivisionError):
        m.calculate("1 / 0")
