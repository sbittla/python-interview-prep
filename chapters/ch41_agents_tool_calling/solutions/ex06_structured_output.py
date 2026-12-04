"""
Exercise 06 — Structured Outputs: Schema Validation and a Repair Loop   [Tier: ★ Core]
Chapter 41 · Pattern: validate -> feed errors back -> retry (bounded) · Target time: 35 min

Problem
-------
You ask a model to turn a support e-mail into JSON that downstream code stores in a database.
"Usually valid" is not good enough: one string where an integer belongs breaks the insert.

1. ``validate(instance, schema)`` checks a JSON value against a JSON-Schema *subset* and returns
   **all** errors as ``"<path>: <message>"`` strings (``[]`` means valid), paths like
   ``$.tags[1]``. Supported keywords: ``type`` (string, integer, number, boolean, null, object,
   array, or a list of these), ``enum``, ``properties``, ``required``,
   ``additionalProperties: false``, ``items``, ``minimum``/``maximum``,
   ``minLength``/``maxLength``, ``minItems``/``maxItems``. ``True`` is not an integer; ``3`` is
   a valid number.
2. ``extract_json(text)`` returns the first JSON *object* embedded in model text (models add
   "Sure! Here it is:" and code fences). Raise ``ValueError`` when there is none.
3. ``generate_structured(llm, instruction, schema, max_attempts=3)`` asks the model, extracts,
   validates and — on failure — appends the model's reply and a ``user`` message listing the
   errors, then asks again. Return ``StructuredResult(value, attempts, history)`` where
   ``history`` holds the error list of every failed attempt; raise ``StructuredOutputError``
   (carrying that history) after ``max_attempts`` failures.

Examples
--------
>>> validate({"priority": "high"}, {"type": "object", "properties": {"priority": {"type": "integer"}}})
['$.priority: expected integer, got string']
>>> extract_json('Sure! {"a": 1} Hope that helps.')
{'a': 1}

Constraints
-----------
- Errors are deterministic: object keys are visited in schema order, then sorted extras.
- Standard library only. The model is Exercise 01's ``ScriptedLLM``.
- Stricter than full JSON Schema on one point: here ``5.0`` is a number, not an integer
  (JSON Schema accepts it as an integer because its value is integral).

Approach ladder
---------------
1. Brute force — ``json.loads(reply)`` and hope: crashes on prose around the JSON and accepts
   any shape; the bad value fails later, in the database.
2. Improved   — hand-written ``isinstance`` checks that raise on the first problem: one error
   per round trip, so a reply with three mistakes costs three extra model calls; the checks
   drift from the documented schema.
3. Optimal    — one schema drives the prompt and a validator that reports *every* error with
   its path; feed them back once per attempt. O(size of the value) per validation;
   at most ``max_attempts`` model calls.

Hints
-----
- ``json.JSONDecoder().raw_decode(text, i)`` parses a value starting at index ``i`` and tells
  you where it ended — try it at every ``{``.
- Check ``bool`` before ``int``; ``isinstance(True, int)`` is ``True``.
- Keep recursing into children even after a parent error is found? Only when the type matched.

Follow-ups
----------
- Some model APIs can constrain decoding to a JSON schema. You still validate: business rules
  ("refund <= order total", date ordering) are not expressible in the schema subset.
- When should you *not* retry? When the input lacks the information (no order id in the e-mail):
  allow ``null`` in the schema instead of forcing the model to invent a value.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from ex01_mock_llm import ScriptedLLM

_JSON_TYPES = {"string": str, "boolean": bool, "null": type(None), "object": dict, "array": list}


class StructuredOutputError(ValueError):
    def __init__(self, message: str, history: list[list[str]]) -> None:
        super().__init__(message)
        self.history = history


def type_name(value) -> str:
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    for name, py in _JSON_TYPES.items():
        if isinstance(value, py):
            return name
    return type(value).__name__


def is_type(value, kind: str) -> bool:
    actual = type_name(value)
    return actual == kind or (kind == "number" and actual == "integer")


def validate(instance, schema: dict, path: str = "$") -> list[str]:
    errors: list[str] = []
    kinds = schema.get("type")
    if kinds is not None:
        kinds = [kinds] if isinstance(kinds, str) else kinds
        if not any(is_type(instance, k) for k in kinds):
            return [f"{path}: expected {' or '.join(kinds)}, got {type_name(instance)}"]
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: {instance!r} is not one of {schema['enum']}")
    if is_type(instance, "number"):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum {schema['maximum']}")
    if isinstance(instance, str):
        if len(instance) < schema.get("minLength", 0):
            errors.append(f"{path}: shorter than minLength {schema['minLength']}")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"{path}: longer than maxLength {schema['maxLength']}")
    if isinstance(instance, list):
        if len(instance) < schema.get("minItems", 0):
            errors.append(f"{path}: fewer than minItems {schema['minItems']}")
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            errors.append(f"{path}: more than maxItems {schema['maxItems']}")
        if "items" in schema:
            for i, item in enumerate(instance):
                errors += validate(item, schema["items"], f"{path}[{i}]")
    if isinstance(instance, dict):
        props = schema.get("properties", {})
        for name in schema.get("required", []):
            if name not in instance:
                errors.append(f"{path}: missing required property {name!r}")
        for name, sub in props.items():
            if name in instance:
                errors += validate(instance[name], sub, f"{path}.{name}")
        if schema.get("additionalProperties") is False:
            for name in sorted(set(instance) - set(props)):
                errors.append(f"{path}: unexpected property {name!r}")
    return errors


def extract_json(text: str) -> dict:
    decoder = json.JSONDecoder()
    start = text.find("{")
    while start != -1:
        try:
            value, _ = decoder.raw_decode(text, start)
        except json.JSONDecodeError:
            pass
        else:
            if isinstance(value, dict):
                return value
        start = text.find("{", start + 1)
    raise ValueError("no JSON object found in the reply")


@dataclass
class StructuredResult:
    value: dict
    attempts: int
    history: list[list[str]] = field(default_factory=list)


def generate_structured(llm, instruction: str, schema: dict, max_attempts: int = 3) -> StructuredResult:
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")
    messages = [{"role": "system", "content": "Reply with one JSON object matching this schema: "
                 + json.dumps(schema, sort_keys=True)},
                {"role": "user", "content": instruction}]
    history: list[list[str]] = []
    for attempt in range(1, max_attempts + 1):
        reply = llm.complete(messages)
        try:
            value = extract_json(reply)
            errors = validate(value, schema)
        except ValueError as exc:
            errors = [f"$: {exc}"]
        if not errors:
            return StructuredResult(value, attempt, history)
        history.append(errors)
        messages.append({"role": "assistant", "content": reply})
        messages.append({"role": "user", "content": "Your JSON was invalid:\n- "
                         + "\n- ".join(errors) + "\nReply with the corrected JSON object only."})
    raise StructuredOutputError(f"no valid output after {max_attempts} attempts", history)


TICKET_SCHEMA = {
    "type": "object",
    "properties": {
        "category": {"type": "string", "enum": ["billing", "bug", "account"]},
        "priority": {"type": "integer", "minimum": 1, "maximum": 5},
        "summary": {"type": "string", "minLength": 5, "maxLength": 60},
        "order_id": {"type": ["string", "null"]},
        "tags": {"type": "array", "items": {"type": "string"}, "maxItems": 3},
    },
    "required": ["category", "priority", "summary", "order_id"],
    "additionalProperties": False,
}

EMAIL = "I was charged twice for order A-1001 and nobody answers. Fix this today!"


def main() -> None:
    print("== validate")
    samples = [
        {"category": "billing", "priority": 2, "summary": "Double charge", "order_id": "A-1001"},
        {"category": "refund", "priority": True, "summary": "x", "tags": ["a", 7], "mood": "angry"},
        {"category": "bug", "priority": 9.5, "summary": "Crash on login", "order_id": None,
         "tags": ["a", "b", "c", "d"]},
        ["not", "an", "object"],
    ]
    for s in samples:
        print(f"  {json.dumps(s)[:70]}")
        for e in validate(s, TICKET_SCHEMA) or ["valid"]:
            print(f"      {e}")

    print("== repair loop")
    llm = ScriptedLLM([
        'Sure! Here is the ticket:\n{"category": "billing", "priority": "high", '
        '"summary": "Customer charged twice for one order"}',
        '```json\n{"category": "billing", "priority": 5, "summary": "Charged twice", '
        '"order_id": "A-1001", "tags": "payments"}\n```',
        '{"category": "billing", "priority": 5, "summary": "Charged twice", '
        '"order_id": "A-1001", "tags": ["payments"]}',
    ])
    res = generate_structured(llm, EMAIL, TICKET_SCHEMA)
    for i, errs in enumerate(res.history, 1):
        print(f"  attempt {i} errors: {errs}")
    print(f"  attempt {res.attempts} value: {json.dumps(res.value, sort_keys=True)}")
    print(f"  model calls: {len(llm.calls)}; last prompt has {len(llm.calls[-1])} messages")

    print("== gives up")
    try:
        generate_structured(ScriptedLLM(["no JSON here", "still none"]), EMAIL, TICKET_SCHEMA, 2)
    except StructuredOutputError as exc:
        print(f"  StructuredOutputError: {exc}; history={exc.history}")


if __name__ == "__main__":
    main()
