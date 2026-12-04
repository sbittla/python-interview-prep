# Chapter 42 — Production Patterns for LLM Systems

Manuscript: `manuscript/ch42_llm_production_patterns.md`. Standard library + pytest only. No
network and no API keys. Every exercise talks to a deterministic mock LLM client
(`mockllm.MockLLM`) on a virtual clock (`simclock.py`), so a "2 second" call finishes instantly
and every printed time is an exact simulated time.

| ID | Title | Tier | Pattern | Rungs implemented | Section |
|---|---|---|---|---|---|
| ex01 | [Timeouts, deadlines and cancellation](solutions/ex01_timeouts_deadlines.py) | ★ | per-call timeout + propagated deadline | no timeout → fixed per-step `wait_for` → shared `Deadline`; hedged request that cancels the loser | 42.1, 42.10 |
| ex02 | [Bounded fan-out](solutions/ex02_bounded_fanout.py) | ★ | semaphore + `gather(return_exceptions=True)` | sequential → plain `gather` → semaphore per task | 42.2 |
| ex03 | [Backoff with jitter, Retry-After, idempotency](solutions/ex03_backoff_idempotency.py) | ★ | capped backoff + idempotency key | no / full / equal / decorrelated jitter; herd demo; retry loop with key | 42.3 |
| ex04 | [Circuit breaker](solutions/ex04_circuit_breaker.py) | ★ | three-state machine | no breaker → closed/open/half-open with probe limit | 42.4 |
| ex05 | [Streaming parsers](solutions/ex05_streaming_parsers.py) | ★ | incremental parser state | parse at end → reparse each chunk → SSE + UTF-8 + JSON scanners | 42.5 |
| ex06 | [Resilient batch client](solutions/ex06_partial_failure.py) | ★ | timeout + retry + semaphore + fallback per item | all-or-nothing `gather` → per-item status, coverage, retry-failed | 42.6 |
| ex07 | [Requests- and tokens-per-minute quota](solutions/ex07_quota_handling.py) | ★ | async dual token bucket | RPM only → RPM + TPM with reserve/settle and shared pause | 42.7 |
| ex08 | [TTL, single-flight and semantic cache](solutions/ex08_caching.py) | ★ | TTL + LRU, coalescing, similarity | exact dict → TTL/LRU + full key + single-flight → semantic layer | 42.8 |
| ex09 | [Static vs continuous batching](solutions/ex09_batching.py) | ★ | step simulator | one at a time → static → continuous | 42.9 |
| ex10 | [Cost accounting and latency budgets](solutions/ex10_cost_latency_budget.py) | ★ | `Decimal` money + pre-flight check | per-call cost → ledger with worst-case check; TTFT/TPOT budget; percentiles | 42.10 |
| ex11 | [PII redaction, injection basics, output guardrails](solutions/ex11_safety_guardrails.py) | ★ | validated detectors + structural checks | regex + Luhn → injection heuristics, escaped delimiters, output validation | 42.11 |
| ex12 | [GPU memory, quantisation, LoRA](solutions/ex12_gpu_memory.py) | ◆ | back-of-envelope sizing | weights → weights + KV cache + reserve; per-group quantisation; LoRA counts | 42.12 |

Shared helpers (not exercises; identical copies in `solutions/` and `exercises/`):

- `simclock.py`: `run(coro)` runs a coroutine on a fresh virtual-time event loop starting at
  t = 0; `now()` returns the simulated time. `asyncio.sleep`, `wait_for`, `Semaphore` and
  `gather` work unchanged.
- `mockllm.py`: `MockLLM(script, latency=, default=, by_prompt=, outages=, name=)` with
  `complete(prompt, max_tokens=, idempotency_key=)` and `stream(chunks, delay=, fail_after=)`.
  Script entries: `ok[:s]`, `503[:s]`, `429:<retry_after>`, `400`, `hang`, `lost` (the server
  did the work but the reply was lost). Errors: `RateLimitError`, `ServerError` (retryable),
  `BadRequestError` (not). It records `log`, `peak` concurrency and `executions`.

All model names, prices and model configurations are made-up examples.

## How to run

```bash
.venv/Scripts/python chapters/ch42_llm_production_patterns/solutions/ex06_partial_failure.py
.venv/Scripts/python -m pytest chapters/ch42_llm_production_patterns                   # solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch42_llm_production_patterns  # your stubs
.venv/Scripts/python tools/run_all.py --chapter 42                                     # outputs/
.venv/Scripts/python tools/run_all.py --chapter 42 --check                             # determinism
```

Work in `exercises/`: the stubs raise `NotImplementedError` and carry hints and
wrong-but-tempting answers in place of the approach ladder. Expected output is in `outputs/`.

## Determinism

Simulated time only: no wall-clock timings are printed. Jitter uses a seeded `random.Random`
passed in by the caller. Money uses `Decimal`. Ties in schedulers are broken by arrival, then id.
