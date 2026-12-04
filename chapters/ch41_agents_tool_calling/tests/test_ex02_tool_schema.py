from __future__ import annotations

from typing import Literal, Optional

import pytest


def add(a: int, b: int = 0) -> int:
    "Add two integers."
    return a + b


def test_examples(load):
    m = load("ex02_tool_schema")
    assert m.function_to_schema(add)["parameters"]["required"] == ["a"]


def test_schema_shape(load):
    m = load("ex02_tool_schema")
    s = m.function_to_schema(m.get_weather)
    assert s["name"] == "get_weather"
    assert s["description"] == "Get the current weather for a city."
    p = s["parameters"]
    assert p["type"] == "object" and p["additionalProperties"] is False
    assert p["required"] == ["city"]
    assert p["properties"]["city"] == {"type": "string", "description": 'City name, e.g. "Oslo".'}
    assert p["properties"]["unit"]["enum"] == ["celsius", "fahrenheit"]
    assert p["properties"]["unit"]["default"] == "celsius"


def test_type_mapping(load):
    m = load("ex02_tool_schema")
    t = m.type_to_schema
    assert t(bool) == {"type": "boolean"} and t(float) == {"type": "number"}
    assert t(list[int]) == {"type": "array", "items": {"type": "integer"}}
    assert t(list) == {"type": "array"}
    assert t(dict[str, int]) == {"type": "object"}
    assert t(Literal[1, 2]) == {"type": "integer", "enum": [1, 2]}
    assert t(Optional[int]) == {"anyOf": [{"type": "integer"}, {"type": "null"}]}
    assert t(int | None) == t(Optional[int])
    with pytest.raises(TypeError):
        t(set)


def test_rejects_undescribable_functions(load):
    m = load("ex02_tool_schema")

    def no_hint(x):
        return x

    def star(*args: int):
        return args

    for fn in (no_hint, star):
        with pytest.raises(TypeError):
            m.function_to_schema(fn)


@pytest.mark.parametrize("name, args, exc, fragment", [
    ("get_weather", {}, "ToolArgumentError", "missing required"),
    ("get_weather", {"city": "Oslo", "unit": "kelvin"}, "ToolArgumentError", "one of"),
    ("get_weather", {"city": "Oslo", "country": "NO"}, "ToolArgumentError", "unexpected"),
    ("get_weather", {"city": 7}, "ToolArgumentError", "is not string"),
    ("search_docs", {"query": "x", "tags": ["a"], "limit": True}, "ToolArgumentError", "integer or null"),
    ("search_docs", {"query": "x", "tags": ["a", 3]}, "ToolArgumentError", "tags"),
    ("search_docs", {"query": "x", "tags": "a"}, "ToolArgumentError", "array"),
    ("send_email", {"to": "a@b.c"}, "ToolNotFound", "unknown tool"),
])
def test_validation_failures(load, name, args, exc, fragment):
    m = load("ex02_tool_schema")
    reg = m.build_demo_registry()
    with pytest.raises(getattr(m, exc), match=fragment):
        reg.call(name, args)


def test_non_dict_arguments_and_successful_calls(load):
    m = load("ex02_tool_schema")
    reg = m.build_demo_registry()
    with pytest.raises(m.ToolArgumentError, match="must be an object"):
        reg.validate("get_weather", ["Oslo"])
    assert reg.call("get_weather", {"city": "Lisbon", "unit": "fahrenheit"})["temp"] == 66.2
    assert reg.call("search_docs", {"query": "q", "tags": ["b", "a"], "limit": None}) == ["doc:q:a", "doc:q:b"]
    assert issubclass(m.ToolNotFound, m.ToolError) and issubclass(m.ToolArgumentError, m.ToolError)


def test_number_accepts_int_but_not_bool(load):
    m = load("ex02_tool_schema")
    assert m.matches_type(3, {"type": "number"}) and m.matches_type(2.5, {"type": "number"})
    assert not m.matches_type(True, {"type": "number"})
    assert not m.matches_type(True, {"type": "integer"})
    assert m.matches_type(None, {"type": "null"})


def test_registry_duplicates_and_order(load):
    m = load("ex02_tool_schema")
    reg = m.build_demo_registry()
    assert reg.names() == ["get_weather", "search_docs"]
    assert [s["name"] for s in reg.schemas()] == reg.names()
    with pytest.raises(ValueError, match="duplicate"):
        reg.register(m.get_weather)
