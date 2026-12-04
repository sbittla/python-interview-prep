"""
Exercise 02 — Tool Registry from Signatures and Type Hints          [Tier: ★ Core]
Chapter 41 · Pattern: introspection / registry · Target time: 30 min

Problem
-------
LLM APIs describe tools with JSON-Schema-like dictionaries. Writing them by hand duplicates the
function signature and drifts out of date. Generate them from the Python function instead:

``function_to_schema(fn)`` returns::

    {"name": fn.__name__,
     "description": <first paragraph of the docstring>,
     "parameters": {"type": "object",
                    "properties": {<param>: {<type schema>, "description": ...}},
                    "required": [<params without defaults>],
                    "additionalProperties": False}}

Type mapping: ``str``->string, ``int``->integer, ``float``->number, ``bool``->boolean,
``list[X]``->array with ``items`` (bare ``list``->array), ``dict``->object,
``Literal["a","b"]``->string enum, ``X | None`` / ``Optional[X]`` ->
``{"anyOf": [<schema of X>, {"type": "null"}]}`` (so the model may send ``null``; the parameter is
still optional only if it has a default). Parameter descriptions come from an ``Args:`` section in
the docstring.

``ToolRegistry`` registers functions (usable as a decorator), lists schemas sorted by name, and
``call(name, arguments)`` validates arguments against the schema (unknown tool, missing required,
unexpected argument, wrong type — ``bool`` is not an ``integer``; an ``int`` is an acceptable
``number``) before invoking the function.

Examples
--------
>>> def add(a: int, b: int = 0) -> int:
...     "Add two integers."
...     return a + b
>>> function_to_schema(add)["parameters"]["required"]
['a']

Constraints
-----------
- Works with ``from __future__ import annotations`` (annotations are strings — use
  ``typing.get_type_hints``).

Hints
-----
- ``typing.get_origin(list[int]) is list``; ``get_args(list[int]) == (int,)``.
- ``X | None`` has origin ``types.UnionType``; ``Optional[X]`` has origin ``typing.Union``.
- Check ``bool`` before ``int`` — ``isinstance(True, int)`` is ``True``.

Wrong-but-tempting
------------------
- Reading ``param.annotation``: under ``from __future__ import annotations`` it is the string
  "int".
- ``isinstance(value, int)`` for integers: it accepts ``True``.
- Silently coercing "3" to 3: hides the model's mistake and still fails on "three".

Follow-ups
----------
- How would you support nested dataclass / TypedDict parameters? (Recurse over fields.)
- Should validation coerce ``"3"`` to ``3``? (Usually no: report the error so the model learns.)
"""
from __future__ import annotations

import inspect
import types
import typing
from typing import Any, Callable, Literal, Optional

_PRIMITIVES = {str: "string", int: "integer", float: "number", bool: "boolean", dict: "object",
               list: "array", type(None): "null"}


class ToolError(Exception):
    """Base class for tool-dispatch errors (reported back to the model, not crashed on)."""


class ToolNotFound(ToolError):
    pass


class ToolArgumentError(ToolError):
    pass


def type_to_schema(tp: Any) -> dict:
    raise NotImplementedError("TODO")


def parse_docstring(doc: str | None) -> tuple[str, dict[str, str]]:
    """Return (description, {param: description}) from a Google-style docstring."""
    if not doc:
        return "", {}
    doc = inspect.cleandoc(doc)
    description = doc.split("\n\n")[0].replace("\n", " ").strip()
    params: dict[str, str] = {}
    in_args = False
    for line in doc.splitlines():
        if line.strip() in ("Args:", "Arguments:"):
            in_args = True
            continue
        if in_args:
            if not line.startswith((" ", "\t")) and line.strip():
                break  # next section
            name, sep, text = line.strip().partition(":")
            if sep:
                params[name.split("(")[0].strip()] = text.strip()
    return description, params


def function_to_schema(fn: Callable) -> dict:
    raise NotImplementedError("TODO")


def matches_type(value: Any, schema: dict) -> bool:
    raise NotImplementedError("TODO")


def describe(schema: dict) -> str:
    """Short human-readable type for error messages: 'integer', "one of ['a', 'b']", ..."""
    if "enum" in schema:
        return f"one of {schema['enum']}"
    if "anyOf" in schema:
        return " or ".join(describe(s) for s in schema["anyOf"])
    return schema.get("type", "any")


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, tuple[Callable, dict]] = {}

    def register(self, fn: Callable) -> Callable:
        schema = function_to_schema(fn)
        if schema["name"] in self._tools:
            raise ValueError(f"duplicate tool {schema['name']!r}")
        self._tools[schema["name"]] = (fn, schema)
        return fn  # usable as a decorator

    def schemas(self) -> list[dict]:
        return [self._tools[n][1] for n in sorted(self._tools)]

    def names(self) -> list[str]:
        return sorted(self._tools)

    def validate(self, name: str, arguments: dict) -> None:
        raise NotImplementedError("TODO")

    def call(self, name: str, arguments: dict) -> Any:
        raise NotImplementedError("TODO")


# ---- demo tools -------------------------------------------------------------------------------
def get_weather(city: str, unit: Literal["celsius", "fahrenheit"] = "celsius") -> dict:
    """Get the current weather for a city.

    Args:
        city: City name, e.g. "Oslo".
        unit: Temperature unit for the answer.
    """
    temps_c = {"Oslo": 4.0, "Lisbon": 19.0}
    t = temps_c.get(city, 15.0)
    return {"city": city, "temp": t if unit == "celsius" else round(t * 9 / 5 + 32, 1), "unit": unit}


def search_docs(query: str, tags: list[str], limit: Optional[int] = 3) -> list[str]:
    """Search internal documentation.

    Args:
        query: Free-text query.
        tags: Restrict results to these tags.
        limit: Maximum number of results.
    """
    return [f"doc:{query}:{t}" for t in sorted(tags)][: limit or 3]


def build_demo_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(get_weather)
    registry.register(search_docs)
    return registry


def main() -> None:
    import json

    registry = build_demo_registry()

    print("== generated schemas")
    for schema in registry.schemas():
        print(json.dumps(schema, indent=2))
    print("== calls")
    cases = [
        ("get_weather", {"city": "Oslo"}),
        ("get_weather", {"city": "Lisbon", "unit": "fahrenheit"}),
        ("search_docs", {"query": "retry", "tags": ["sre", "api"], "limit": 1}),
        ("get_weather", {}),
        ("get_weather", {"city": "Oslo", "unit": "kelvin"}),
        ("get_weather", {"city": "Oslo", "country": "NO"}),
        ("search_docs", {"query": "x", "tags": ["a"], "limit": True}),
        ("search_docs", {"query": "x", "tags": ["a"], "limit": None}),
        ("search_docs", {"query": "x", "tags": "a"}),
        ("send_email", {"to": "a@b.c"}),
    ]
    for name, args in cases:
        try:
            print(f"  {name}({args}) -> {registry.call(name, args)}")
        except ToolError as exc:
            print(f"  {name}({args}) -> {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()
