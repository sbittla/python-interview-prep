# Chapter 41 — Agents, Tool Calling and Structured Outputs

Manuscript: `manuscript/ch41_agents_tool_calling.md`. Standard library + pytest only. No network,
no API keys: every "LLM" is a deterministic mock (`ScriptedLLM`, `RuleBasedLLM` in ex01, or a
rule-based policy class that reads the transcript). Exercises build on each other: later
solutions import earlier ones from the same folder (`from ex02_tool_schema import ToolRegistry`).

| ID | Title | Tier | Pattern | Rungs / key cases | Section |
|---|---|---|---|---|---|
| ex01 | [Deterministic mock LLM and output parser](solutions/ex01_mock_llm.py) | ★ | test double + defensive parsing | raw `json.loads` → try/except → normalise + validate every field | 41.1 |
| ex02 | [Tool registry from signatures and type hints](solutions/ex02_tool_schema.py) | ★ | introspection, schema validation | hand-written schema → `inspect` → `get_type_hints`; unknown tool, missing/extra/wrong-type args, `bool` ≠ integer | 41.1, 41.4 |
| ex03 | [The function-calling loop](solutions/ex03_function_calling_loop.py) | ★ | model → tool → model loop | one call → `while True` → bounded loop, errors as observations | 41.1 |
| ex04 | [ReAct loop with step limits](solutions/ex04_react_loop.py) | ★ | text protocol + stop conditions | until "Final Answer" → `max_steps` → repeat / parse-streak / step guards; AST calculator | 41.2 |
| ex05 | [Tool errors and retries](solutions/ex05_tool_errors_retries.py) | ★ | classify + bounded backoff | propagate → retry everything → retry transient only, injected `sleep` | 41.3 |
| ex06 | [Structured outputs: validation and repair](solutions/ex06_structured_output.py) | ★ | validate → feedback → retry | `json.loads` → first-error checks → all errors with paths + repair loop | 41.4 |
| ex07 | [Conversation memory and state](solutions/ex07_conversation_memory.py) | ★ | pinned + exchange window + summary | resend all → last-N (orphans) → exchange-aware trim; durable facts | 41.5 |
| ex08 | [Parallel tool calls and run budgets](solutions/ex08_parallel_calls_budget.py) | ★ | ordered fan-out/fan-in, pre-flight guards | sequential → completion-order threads → `pool.map`; model-call / token / tool-call budgets | 41.1, 41.2 |
| ex09 | [Planner / executor](solutions/ex09_planner_executor.py) | ◆ | plan as data, static checks, replan | step-per-call → blind plan → validate, execute, replan | 41.2, 41.7 |
| ex10 | [Minimal MCP-style server and client](solutions/ex10_mcp_basics.py) | ◆ | JSON-RPC 2.0 over a line transport | `initialize`, `tools/list`, `tools/call`, notifications, error codes | 41.6 |
| ex11 | [Evaluating agent traces](solutions/ex11_trace_eval.py) | ★ | trajectory metrics + regression gate | eyeball → answer accuracy → answer + trajectory metrics, gate | 41.7 |
| ex12 | [Mini support agent, end to end](solutions/ex12_mini_agent.py) | ★ | composition | registry + retries + trimming + schema'd final + step limit + approval guard + at most one refund per order (duplicates refused) | 41.7 |

## Message format used throughout

Provider-neutral, chosen for this chapter (real APIs differ in field names):

- model reply: `{"type": "tool_call", "id", "name", "arguments"}`, `{"type": "tool_calls", "calls": [...]}`
  (ex08) or `{"type": "final", "content"}`; plain prose is treated as a final answer;
- transcript: `{"role": "system" | "user" | "assistant" | "tool", "content"}`; tool messages carry
  `tool_call_id`; tool results are JSON `{"ok": true, "result": ...}` or `{"ok": false, "error": ...}`.

## How to run

```bash
.venv/Scripts/python chapters/ch41_agents_tool_calling/solutions/ex03_function_calling_loop.py
.venv/Scripts/python -m pytest chapters/ch41_agents_tool_calling                   # reference solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch41_agents_tool_calling  # your stubs
.venv/Scripts/python tools/run_all.py --chapter 41                                 # regenerate outputs/
.venv/Scripts/python tools/run_all.py --chapter 41 --check                         # determinism check
```

Work in `exercises/`. The stubs raise `NotImplementedError` and carry hints and
wrong-but-tempting answers in place of the approach ladder. The mocks, demo tools and
dataclasses are already written. Because later stubs import earlier ones, finish them in order.
The expected program output is in `outputs/`.

## Determinism

Mock models are pure functions of the transcript. Backoff delays go to an injected `sleep`
and are recorded, never slept. Parallel results are returned in call order whatever order the
threads finish in; ex08's test proves the calls overlap by using a `threading.Barrier`, not a
timer. Tool payloads use `json.dumps(..., sort_keys=True)`. Token counts are whitespace words +
4 per message (a stand-in for a tokenizer, → §38.3).
