# Chapter 41. Agents, Tool Calling and Structured Outputs

★ Core · Track L · Study time ≈ 6 h · Prerequisites: §31.3, §38.3, §40.8

**Learning objectives**

- Write bounded tool-calling and ReAct loops that turn failures into data.
- Validate arguments and outputs against a schema; repair by feedback.
- Budget runs, trim memory, evaluate traces.

> **Recognise it**
>
> | You hear | Reach for |
> |---|---|
> | "let the model look things up / act" | tool-calling loop + registry |
> | "it loops forever" / "the API is flaky" | step cap, budgets / retry transient errors |
> | "downstream code needs JSON" | schema validation + repair |

Models are deterministic mocks (→ §31.3). A reply is a tool call (id, name, JSON arguments) or
a final answer; results return as `tool` messages with the call id (real APIs rename fields).

## 41.1 Function-calling loop (lab, with a deterministic mock LLM)

**Worked problem 1: the loop with validation and a step limit.** *Rung 1*, one call: no
multi-step tasks. *Rung 2*, `while True`: loops forever; one exception kills it. *Rung 3*,
below: ≤ `max_turns` model calls, each resending the transcript (§41.5); failures become
observations. Why move up: bounded cost, and the model can recover.

```python
import json

TOOLS = {"get_weather": (lambda city: {"Oslo": 4}[city], {"city": str})}

def call_tool(name, args) -> dict:
    if name not in TOOLS:                                   # the model's mistake: say so
        return {"ok": False, "error": f"unknown tool {name!r}; tools: {sorted(TOOLS)}"}
    fn, params = TOOLS[name]
    if not isinstance(args, dict) or set(args) != set(params) or any(
            type(args[k]) is not t for k, t in params.items()):     # validate before acting
        return {"ok": False, "error": f"bad arguments {args!r} for {name}"}
    try:
        return {"ok": True, "result": fn(**args)}
    except Exception as exc:          # simplified; §41.3 classifies and hides internal errors
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

def run(llm, question: str, max_turns: int = 5):
    messages = [{"role": "user", "content": question}]
    for turn in range(1, max_turns + 1):                    # bounds model calls = cost
        raw = llm(messages)
        messages.append({"role": "assistant", "content": raw})
        try:
            reply = json.loads(raw)
            if reply["type"] == "final":
                return reply["content"], "final", turn, messages
            call_id, name, args = reply["id"], reply["name"], reply.get("arguments", {})
        except (ValueError, KeyError, TypeError) as exc:     # malformed: ask again
            messages.append({"role": "user", "content": f"Invalid reply ({exc!r}); send JSON."})
            continue
        result = json.dumps(call_tool(name, args))
        messages.append({"role": "tool", "tool_call_id": call_id, "content": result})
    return None, "max_turns", max_turns, messages

call = '{"type": "tool_call", "id": "%s", "name": "%s", "arguments": %s}'
replies = iter([call % (1, "weather", "{}"), call % (2, "get_weather", '{"town": "Oslo"}'),
                (call % (3, "get_weather", '{"city": "Oslo"}'))[:-2],
                call % (4, "get_weather", '{"city": "Oslo"}'), '{"type": "final", "content": "4 C"}'])
*result, msgs = run(lambda m: next(replies), "Weather in Oslo?")
print(result, *[m["content"] for m in msgs if m["role"] != "assistant"][1:], sep="\n")
print(run(lambda m: call % (5, "get_weather", '{"city": "Lima"}'), "?", max_turns=3)[:3])
```

```text
['4 C', 'final', 5]
{"ok": false, "error": "unknown tool 'weather'; tools: ['get_weather']"}
{"ok": false, "error": "bad arguments {'town': 'Oslo'} for get_weather"}
Invalid reply (JSONDecodeError("Expecting ',' delimiter: line 1 column 85 (char 84)")); send JSON.
{"ok": true, "result": 4}
(None, 'max_turns', 3)
```

**Edge-case checklist:** unknown tool; missing, extra or wrong-typed arguments; arguments as a
JSON string; a raising tool; the turn cap. **Wrong but tempting:** omitting the raw assistant
reply from the transcript. **Follow-up:** parallel calls, results in *call* order
(`ThreadPoolExecutor.map`); budgets checked *before* spending.
→ repo: `chapters/ch41_agents_tool_calling/solutions/ex03_function_calling_loop.py`,
`chapters/ch41_agents_tool_calling/solutions/ex08_parallel_calls_budget.py`

## 41.2 ReAct-style loop with step limits

ReAct (Yao et al., 2022): the model writes `Thought:` / `Action: tool[input]` lines; *your code*
runs the action and appends `Observation: ...`.

**Worked problem 2: error recovery and stop conditions.** *Rung 1:* loop until "Final
Answer" (may never come). *Rung 2:* `max_steps`; an obvious loop burns the budget. *Rung 3:*
named guards: same action twice, two unparseable replies, step cap; O(steps) model calls. Why
move up: stop early and know why.

```python
import re

ACTION = re.compile(r"^Action:\s*(\w+)\[(.*)\]\s*$", re.M)
FINAL = re.compile(r"^Final Answer:\s*(.*)$", re.M)

def react(llm, tools: dict, question: str, max_steps: int = 5):
    pad, last, bad_streak = [], None, 0
    for step in range(1, max_steps + 1):
        reply = llm("\n".join([f"Question: {question}", *pad]))
        act, fin = ACTION.search(reply), FINAL.search(reply)
        if fin and not (act and act.start() < fin.start()):
            return fin.group(1), "final_answer", step
        if not act:                                     # neither format: one warning, then stop
            bad_streak += 1
            if bad_streak == 2:
                return None, "parse_errors", step
            pad.append("Observation: error: use 'Action: tool[input]' or 'Final Answer: ...'")
            continue
        bad_streak, action = 0, (act.group(1), act.group(2))
        if action == last:                              # same call again: it will loop
            return None, "repeated_action", step
        last = action
        try:                                            # unknown tool or tool error -> observation
            obs = tools[action[0]](action[1])
        except Exception as exc:
            obs = f"error: {type(exc).__name__}: {exc}"
        pad += [reply[:act.end()], f"Observation: {obs}"]   # Thought + Action; drop the rest
    return None, "max_steps", max_steps

facts = {"population of lisbon": 545000}
tools = {"lookup": lambda q: facts[q.lower()]}
script = iter(["Thought: look up\nAction: lookup[Lisbon]",
               "Thought: be specific\nAction: lookup[population of Lisbon]\nObservation: 9",
               "Final Answer: 545000"])
print(react(lambda prompt: next(script), tools, "Population of Lisbon?"))
print(react(lambda p: "Action: lookup[Lisbon]", tools, "?"), react(lambda p: "hmm", tools, "?"))
```

```text
('545000', 'final_answer', 3)
(None, 'repeated_action', 2) (None, 'parse_errors', 2)
```

Step 1's `KeyError` became an observation; the next prompt keeps both Thoughts but not the
invented `Observation: 9`.
**Edge-case checklist:** Action and Final Answer together (earlier wins); unknown tools; an
A, B, A, B cycle (only the cap catches it). **Wrong but tempting:** `eval` in a calculator; the
step cap alone. **Planner/executor:** one call returns a JSON plan, validated before acting,
replanned once on error: 1–2 model calls instead of n + 1.
→ repo: `chapters/ch41_agents_tool_calling/solutions/ex04_react_loop.py`,
`chapters/ch41_agents_tool_calling/solutions/ex09_planner_executor.py`

## 41.3 Tool error handling and retries

| Class | Examples | Action |
|---|---|---|
| transient | timeout, reset, HTTP 429/503 | retry, capped exponential backoff |
| invalid input | `ValueError`, `KeyError` | no retry; the model fixes it |
| internal | a bug | no retry; generic message, details to logs |

```python
TRANSIENT = (TimeoutError, ConnectionError)          # plus HTTP 429 / 503

def with_retries(fn, *, sleep, max_attempts=3, base=0.5, cap=4.0):  # sleep: required
    for attempt in range(1, max_attempts + 1):
        try:
            return {"ok": True, "result": fn(), "attempts": attempt}
        except Exception as exc:
            if not isinstance(exc, TRANSIENT) or attempt == max_attempts:
                return {"ok": False, "error": repr(exc), "attempts": attempt}
            sleep(min(cap, base * 2 ** (attempt - 1)))   # injected: tests record, never wait

outcomes = iter([ConnectionError("503"), TimeoutError(), 0.92])
def flaky():
    x = next(outcomes)
    if isinstance(x, Exception):
        raise x
    return x

slept = []
print(with_retries(flaky, sleep=slept.append), slept)
print(with_retries(lambda: {"EUR": 0.92}["JPY"], sleep=slept.append), slept)
```

```text
{'ok': True, 'result': 0.92, 'attempts': 3} [0.5, 1.0]
{'ok': False, 'error': "KeyError('JPY')", 'attempts': 1} [0.5, 1.0]
```

`KeyError` is not retried; no sleep follows the last attempt. Jitter, idempotency: §42.3;
circuit breakers: §42.4.
→ repo: `chapters/ch41_agents_tool_calling/solutions/ex05_tool_errors_retries.py`

## 41.4 Structured outputs with schema validation

**Worked problem 3: validate and repair.** *Rung 1:* `json.loads` and hope; accepts any
shape. *Rung 2:* raise on the first problem: one round trip per mistake. *Rung 3:* report
*every* error with its path, feed them back; O(size of value) per check, ≤ `max_attempts`
calls. Why move up: one repair round fixes all mistakes.

```python
import json

TYPES = {"string": str, "integer": int, "object": dict}

def validate(value, schema: dict, path: str = "$") -> list[str]:
    want = TYPES[schema["type"]]
    if not isinstance(value, want) or isinstance(value, bool):        # True is not an integer
        return [f"{path}: expected {schema['type']}, got {type(value).__name__}"]
    errors = [f"{path}: {value!r} not in {schema['enum']}"] if value not in schema.get("enum", [value]) else []
    if isinstance(value, dict):
        errors += [f"{path}: missing {k!r}" for k in schema.get("required", []) if k not in value]
        errors += [f"{path}: unexpected {k!r}" for k in sorted(set(value) - set(schema.get("properties", {})))]
        for k, sub in schema.get("properties", {}).items():
            if k in value:
                errors += validate(value[k], sub, f"{path}.{k}")      # keep collecting
    return errors

def generate(llm, messages: list, schema: dict, max_attempts: int = 3):
    for attempt in range(1, max_attempts + 1):
        reply = llm(messages)
        try:
            errors = validate(value := json.loads(reply), schema)
        except ValueError as exc:
            errors = [f"$: not JSON ({exc})"]
        if not errors:
            return value, attempt
        messages += [{"role": "assistant", "content": reply},       # show the model its errors
                     {"role": "user", "content": "Fix these errors: " + "; ".join(errors)}]
    raise ValueError(errors)

SCHEMA = {"type": "object", "required": ["category", "priority"], "properties": {
    "category": {"type": "string", "enum": ["billing", "bug"]}, "priority": {"type": "integer"}}}
replies = iter(['{"category": "refund", "priority": "high", "mood": "angry"}',
                '{"category": "billing", "priority": 5}'])
msgs = [{"role": "user", "content": "Charged twice for order A-1001!"}]
print(generate(lambda m: next(replies), msgs, SCHEMA))
print(msgs[-1]["content"])
```

```text
({'category': 'billing', 'priority': 5}, 2)
Fix these errors: $: unexpected 'mood'; $.category: 'refund' not in ['billing', 'bug']; $.priority: expected integer, got str
```

**Edge-case checklist:** fences or prose; a top-level array; `True` as integer; facts absent
from the input (allow `null`). **Wrong but tempting:** a greedy `{.*}` regex; trusting a
schema-constrained decoding mode alone ("refund ≤ order total" still needs your check).
→ repo: `chapters/ch41_agents_tool_calling/solutions/ex06_structured_output.py`

## 41.5 Conversation memory and state

Each call resends the transcript. *Rung 1*, resend all: total tokens over T turns grow as
O(T²) (repo: 924 vs 439 over 6 turns). *Rung 2*, last N messages: loses the system
prompt and can orphan a tool result, which many APIs reject. *Rung 3* (why move up: bounded, no
orphans): pin the system prompt, drop oldest *whole exchanges*; O(n).

```python
def trim(messages: list[dict], budget: int) -> list[dict]:
    size = lambda msgs: sum(len(m["content"].split()) + 4 for m in msgs)   # stand-in tokenizer
    system, exchanges = messages[:1], []                    # pin the system prompt
    for m in messages[1:]:
        if m["role"] == "user" or not exchanges:            # a user message opens an exchange
            exchanges.append([])
        exchanges[-1].append(m)
    while len(exchanges) > 1 and size(system) + sum(map(size, exchanges)) > budget:
        exchanges.pop(0)                                    # drop the oldest whole exchange
    return system + [m for ex in exchanges for m in ex]

chat = [{"role": "system", "content": "You are a weather bot."}]
for i, city in enumerate(["Oslo", "Lima", "Cairo"]):
    chat += [{"role": "user", "content": f"Weather in {city}?"},
             {"role": "assistant", "content": f'call get_weather id=c{i}'},
             {"role": "tool", "content": f"c{i}: 18 C dry"}, {"role": "assistant", "content": "Dry, 18 C."}]
kept = trim(chat, 50)
print([m["role"] for m in kept], kept[1]["content"])
print("last 6:", [m["role"] for m in chat[-6:]])
```

```text
['system', 'user', 'assistant', 'tool', 'assistant'] Weather in Cairo?
last 6: ['tool', 'assistant', 'user', 'assistant', 'tool', 'assistant']
```

The repo adds a bounded summary. Keep durable state (facts, ids) outside the transcript;
cross-session memory is retrieval (→ §40.1).
→ repo: `chapters/ch41_agents_tool_calling/solutions/ex07_conversation_memory.py`

## 41.6 Model Context Protocol (MCP) basics ◆

MCP, an open protocol introduced by Anthropic in November 2024, standardises how an AI
application (*host*, via a *client*) uses *servers* exposing tools, resources and prompts:
JSON-RPC 2.0 over stdio or HTTP; N + M integrations replace N × M.
The repo models `initialize`, the `notifications/initialized` notification (no `id`, no
reply), `tools/list` (name, description, `inputSchema`) and `tools/call`:

```text
   delete_note -> MCPError -32602: unknown tool 'delete_note'; available: ['list_notes', 'read_note']
```

A tool's own failure is a result with `isError: true`, which the model reads; protocol faults
use JSON-RPC codes. Check where your spec revision puts each failure. Server text is untrusted
(→ §42.11).
→ repo: `chapters/ch41_agents_tool_calling/solutions/ex10_mcp_basics.py`

## 41.7 Building a mini agent end-to-end (lab)

`SupportAgent` composes the chapter, plus approval above a refund limit and one refund per
order:

```text
== small refund, flaky DB: stop=final steps=4 slept=[0.5, 1.0]
== over limit, not approved: stop=final steps=4 slept=[]
   budget 120: stop=context_overflow steps=3
```

**Evaluate trajectories too.** `trajectory_rate` is the share of cases whose tool sequence
matches the expected one; `redundant_calls` counts repeats of an earlier successful call with
identical arguments. The gate compares each metric with the baseline and fails if any is worse
by more than 0.05. A sloppy agent answers every case correctly yet fails:

```text
   ['trajectory_rate: 1.0 -> 0.6667', 'mean_model_calls: 2.3333 -> 3.6667', 'tool_error_rate: 0.0 -> 0.25', 'redundant_calls: 0 -> 2']
```

Validate LLM judges (→ §40.10); pipelines at scale: §43.4.
→ repo: `chapters/ch41_agents_tool_calling/solutions/ex12_mini_agent.py`,
`chapters/ch41_agents_tool_calling/solutions/ex11_trace_eval.py`

## Interviewer's view

- Name stop conditions and budgets first; test with a scripted mock.
- Separate model errors (bad JSON or arguments → observations) from tool errors.
- Side-effecting tools: at most once, behind approval.
- Evaluate trajectories, not just answers.

## Exercises

| ID | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | Mock LLM + parser | ★ | test double |
| ex02 | Tool registry | ★ | schema from hints |
| ex03 | Function-calling loop | ★ | bounded loop |
| ex04 | ReAct loop | ★ | stop guards |
| ex05 | Errors and retries | ★ | backoff |
| ex06 | Structured outputs | ★ | repair loop |
| ex07 | Conversation memory | ★ | exchange trimming |
| ex08 | Parallel calls, budgets | ★ | ordered fan-out |
| ex09 | Planner/executor | ◆ | plan validation |
| ex10 | MCP basics | ◆ | JSON-RPC |
| ex11 | Trace evaluation | ★ | trajectory gate |
| ex12 | Mini agent | ★ | composition |

Index: `chapters/ch41_agents_tool_calling/README.md`.

## Checkpoint quiz

1. What does `max_turns` bound?
2. A tool raises `KeyError`. Retry?
3. Why drop whole exchanges rather than oldest messages?
4. Can a 100 %-accurate agent fail the gate?
5. What reply does an MCP notification get?

<details>
<summary>Answers</summary>

1. Model calls, which set cost and latency.
2. No: it fails identically; the model must fix it.
3. Cutting inside one can orphan a tool result or start mid-turn.
4. Yes, if its trajectory regressed: more calls, errors, redundant calls.
5. None; only requests (with an `id`) are answered.

</details>

## Summary card

- Loop: bounded turns; every failure → `{"ok": false}`.
- ReAct: your code writes observations; stop on repeats, parse streaks, step cap.
- Retry transient errors only (capped backoff, injected `sleep`).
- Structured output: all errors with paths, fed back, capped.
- Memory: pin the system prompt; drop whole exchanges.
- MCP: JSON-RPC; `tools/list`, `tools/call`; tool failures as `isError` results.
- Gate answers *and* trajectories.
