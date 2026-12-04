import pytest

TICKET_OK = {"category": "billing", "priority": 2, "summary": "Double charge", "order_id": None}


def test_examples(load):
    m = load("ex06_structured_output")
    schema = {"type": "object", "properties": {"priority": {"type": "integer"}}}
    assert m.validate({"priority": "high"}, schema) == ["$.priority: expected integer, got string"]
    assert m.extract_json('Sure! {"a": 1} Hope that helps.') == {"a": 1}


def test_valid_ticket(load):
    m = load("ex06_structured_output")
    assert m.validate(TICKET_OK, m.TICKET_SCHEMA) == []
    assert m.validate({**TICKET_OK, "tags": []}, m.TICKET_SCHEMA) == []


def test_collects_all_errors_with_paths(load):
    m = load("ex06_structured_output")
    bad = {"category": "refund", "priority": True, "summary": "x", "tags": ["a", 7], "mood": "angry"}
    assert m.validate(bad, m.TICKET_SCHEMA) == [
        "$: missing required property 'order_id'",
        "$.category: 'refund' is not one of ['billing', 'bug', 'account']",
        "$.priority: expected integer, got boolean",
        "$.summary: shorter than minLength 5",
        "$.tags[1]: expected string, got integer",
        "$: unexpected property 'mood'",
    ]


@pytest.mark.parametrize("value, schema, expected", [
    (3, {"type": "number"}, []),
    (5.0, {"type": "integer"}, ["$: expected integer, got number"]),
    (None, {"type": ["string", "null"]}, []),
    (6, {"type": "integer", "minimum": 1, "maximum": 5}, ["$: 6 > maximum 5"]),
    (0, {"type": "integer", "minimum": 1}, ["$: 0 < minimum 1"]),
    ("abcdef", {"type": "string", "maxLength": 3}, ["$: longer than maxLength 3"]),
    ([], {"type": "array", "minItems": 1}, ["$: fewer than minItems 1"]),
    ([[1], ["x"]], {"type": "array", "items": {"type": "array", "items": {"type": "integer"}}},
     ["$[1][0]: expected integer, got string"]),
    ({"a": {"b": 1}}, {"type": "object", "properties": {"a": {"type": "object", "required": ["c"]}}},
     ["$.a: missing required property 'c'"]),
    ("x", {"enum": ["a", "b"]}, ["$: 'x' is not one of ['a', 'b']"]),
])
def test_keywords(load, value, schema, expected):
    m = load("ex06_structured_output")
    assert m.validate(value, schema) == expected


@pytest.mark.parametrize("text, expected", [
    ('```json\n{"a": [1, {"b": 2}]}\n```', {"a": [1, {"b": 2}]}),
    ('note {not json} then {"ok": true}', {"ok": True}),
    ('{"s": "has } brace"}', {"s": "has } brace"}),
])
def test_extract_json(load, text, expected):
    m = load("ex06_structured_output")
    assert m.extract_json(text) == expected


@pytest.mark.parametrize("text", ["no json", "[1, 2]", "{broken"])
def test_extract_json_failure(load, text):
    m = load("ex06_structured_output")
    with pytest.raises(ValueError):
        m.extract_json(text)


def test_repair_loop_feeds_errors_back(load):
    m = load("ex06_structured_output")
    llm = m.ScriptedLLM(['{"category": "bug", "priority": "high", "summary": "Login crash"}',
                         '{"category": "bug", "priority": 4, "summary": "Login crash", "order_id": null}'])
    res = m.generate_structured(llm, "Login crashes", m.TICKET_SCHEMA)
    assert res.attempts == 2 and res.value["priority"] == 4
    assert res.history == [["$: missing required property 'order_id'",
                            "$.priority: expected integer, got string"]]
    feedback = llm.calls[1][-1]["content"]
    assert llm.calls[1][-1]["role"] == "user" and "$.priority" in feedback and "order_id" in feedback


def test_repair_loop_gives_up_with_history(load):
    m = load("ex06_structured_output")
    llm = m.ScriptedLLM(["nothing", '{"category": "bug"}', "{}"])
    with pytest.raises(m.StructuredOutputError) as info:
        m.generate_structured(llm, "x", m.TICKET_SCHEMA, max_attempts=3)
    assert len(info.value.history) == 3 and len(llm.calls) == 3
    assert info.value.history[0] == ["$: no JSON object found in the reply"]
    with pytest.raises(ValueError):
        m.generate_structured(m.ScriptedLLM([]), "x", m.TICKET_SCHEMA, max_attempts=0)


def test_first_attempt_success_uses_one_call(load):
    m = load("ex06_structured_output")
    import json
    llm = m.ScriptedLLM([json.dumps(TICKET_OK)])
    res = m.generate_structured(llm, "x", m.TICKET_SCHEMA)
    assert (res.attempts, res.history, len(llm.calls)) == (1, [], 1)
