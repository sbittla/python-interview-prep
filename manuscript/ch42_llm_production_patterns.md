# Chapter 42. Production Patterns for LLM Systems

★ Core · Track L (M optional) · Study time ≈ 7 h · Prerequisites: §28.7, §28.8, §29.2, §29.5, §39.7

**Learning objectives**

- Survive hangs, 429s and outages: deadlines, bounded fan-out, jittered retries, idempotency,
  circuit breakers, partial results.
- Parse streams incrementally; control cost and latency with caches, quotas, budgets, batching.
- Layer safety mitigations; size GPU memory from stated assumptions.

> **Recognise it**
>
> | You hear | Reach for |
> |---|---|
> | "sometimes hangs", "p99 is awful" | timeout, shared deadline, hedging |
> | "summarise 10,000 chunks" | semaphore + per-item retry + partial results |
> | "429s", "the provider is down" | quota buckets, backoff + jitter, circuit breaker |
> | "costs too much", "will it fit?" | cache, ledger; weights + KV arithmetic |

**Test bench.** `simclock.run(coro)` runs a coroutine on a clock that jumps to the next timer;
`simclock.now()` returns exact simulated seconds. `MockLLM(script)` consumes one entry per call:
`"ok:1.5"`, `"503"`, `"429:3"` (Retry-After), `"400"`, `"hang"`, `"lost"` (work done, reply lost).
Both live in `chapters/ch42_llm_production_patterns/solutions/`; put that folder on
`PYTHONPATH` to run the async listings.

## 42.1 Async API calls: timeouts, cancellation (→ Ch. 28)

`wait_for` and cancellation are §28.7. LLM code adds the **boundary** and the **budget**:

```text
latency 1.999 timeout 2.0 -> ok at t=1.999
latency 2.0   timeout 2.0 -> timeout at t=2
fixed 2 s per step : [('rewrite', 'ok', 1.5), ('answer', 'ok', 3.4), ('check', 'ok', 5.3)]
deadline 4 s, cap 2: [('rewrite', 'ok', 1.5), ('answer', 'ok', 3.4), ('check', 'timeout', 4.0)]
```

The exact tie timed out (CPython 3.12/3.13, simulated and real clocks: when both timers fall due
in the same loop iteration, the timeout's cancel runs before the finished call can resume;
arming order does not matter). Treat the boundary as "too late". Per-step caps add up (5.3 s against a 4 s SLO); a `Deadline` made at the edge gives
each step min(cap, remaining). **Hedging** (a backup
after ≈ p95; cancel and await the loser) costs up to 2× calls: idempotent requests only.
**Wrong but tempting:** `except Exception` around cancellation (`CancelledError` is a
`BaseException`); `task.cancel()` without awaiting the task.
→ repo: `chapters/ch42_llm_production_patterns/solutions/ex01_timeouts_deadlines.py`

## 42.2 Concurrency limits with `asyncio.Semaphore`; `gather(return_exceptions=True)`

Pattern: §28.8. Six 1 s calls, one a 400:

```text
gather_all   : t=0 peak=6 -> raised BadRequestError at t=0 while 5 calls still ran
fan_out k=2 : t=3 peak=2 -> {'BadRequestError': 1, 'ok': 5}
cancelled child is a result: ['CancelledError', 'done']
```

Plain `gather` raises the first error and **does not cancel** the rest: you pay for five unseen
answers. `return_exceptions=True` returns failures as values in input order; a cancelled child
is a `CancelledError`, so filter with `BaseException`. `TaskGroup` (3.11+) cancels siblings.
**Wrong but tempting:** one `async with sem` around the whole `gather`.
→ repo: `chapters/ch42_llm_production_patterns/solutions/ex02_bounded_fanout.py`

## 42.3 Exponential backoff with jitter; idempotency

Full jitter, uniform(0, min(cap, base·2^k)), is §28.7 (tool-call retries → §41.3). LLM additions:

1. **Jitter.** Of 100 clients failing together, all 100 retry in one 100 ms bucket without
   jitter; at most 16 with full jitter (seeded).
2. **Error classes.** Retry 429, 5xx and timeouts, never a 400. `Retry-After` is a floor:
   `429:3` then `ok` logged attempt 2 at t = 4 (3 s wait + 1 s call).
3. **Idempotency.** A timeout may follow completed work. After a `"lost"` reply:

```text
key=None: executions on server = 2, events = ['start', 'ServerError', 'start', 'ok']
key=req-17: executions on server = 1, events = ['start', 'ServerError', 'replayed']
```

**Wrong but tempting:** a new `uuid4()` key per attempt; sleeping after the last attempt.
→ repo: `chapters/ch42_llm_production_patterns/solutions/ex03_backoff_idempotency.py`

## 42.4 Circuit breaker

**Worked problem 1 — breaker with half-open probes.** After N consecutive failures stop calling
for a cooldown, then let one probe through.

- *Rung 1, no breaker:* O(1), but every request waits out its own failure: 8 doomed backend
  calls in the repo's outage replay, against 4 with the breaker.
- *Rung 2, open after N, close fully after the cooldown, O(1):* releases the queued burst onto a backend
  that may still be down.
- *Rung 3, closed → open → half-open, one probe:* O(1) per call; an outage costs ≈ one probe per
  cooldown. Why move up: recovery needs a cheap, bounded test.

```python
class CircuitOpenError(Exception):
    pass

class CircuitBreaker:
    def __init__(self, threshold, cooldown, clock):
        self.threshold, self.cooldown, self.clock = threshold, cooldown, clock
        self._state, self.failures, self.opened_at, self.probing = "closed", 0, 0.0, False

    @property
    def state(self):
        if self._state == "open" and self.clock() - self.opened_at >= self.cooldown:
            self._state, self.probing = "half_open", False     # >=: half-open AT the boundary
        return self._state

    def before_call(self):
        if self.state == "open" or (self._state == "half_open" and self.probing):
            raise CircuitOpenError(self._state)                 # fail fast, no backend call
        self.probing = self._state == "half_open"              # this caller is the probe

    def on_success(self):
        self._state, self.failures = "closed", 0

    def on_failure(self):
        self.failures += 1
        if self._state == "half_open" or self.failures >= self.threshold:
            self._state, self.opened_at = "open", self.clock()  # fresh cooldown

    def on_ignored(self):                                       # e.g. a 400: no verdict
        self.probing = False                                    # free the probe slot

t = 0.0
cb = CircuitBreaker(threshold=2, cooldown=5.0, clock=lambda: t)
cb.on_failure(); cb.on_failure()
for t in (4.999, 5.0):
    print(t, cb.state)
cb.before_call()                                  # the single probe
try:
    cb.before_call()
except CircuitOpenError as exc:
    print("second caller fails fast:", exc)
cb.on_ignored()                                   # the probe got a 400
cb.before_call()                                  # the next caller may probe
t = 5.5
cb.on_failure()                                   # the probe failed
print(cb.state, "until", cb.opened_at + cb.cooldown)
```

```text
4.999 open
5.0 half_open
second caller fails fast: half_open
open until 10.5
```

The repo's async `call()` counts only `ServerError` and timeouts; in its replay two requests
still failed fast after the backend recovered (the price of the cooldown). **Edge-case
checklist:** exactly at the cooldown; a second caller during the probe; a failed probe restarts
the cooldown; a success resets the count; a 400 neither trips nor closes it. **Wrong but
tempting:** counting 400s (one buggy client opens it for all); every caller probing; `>` for
`>=`. **Follow-ups:** failure rate over a window; one breaker per backend; fallback while open
(→ §43.3).
→ repo: `chapters/ch42_llm_production_patterns/solutions/ex04_circuit_breaker.py`

## 42.5 Streaming responses and streaming parsers

**Worked problem 2 — streaming JSON objects.** Chunks split anywhere. **Transport:** SSE events
end at a blank line; buffer *bytes*, cut at `b"\n\n"`, decode whole events only (per-chunk
`decode()` raises on `b"caf\xc3"`). **Payload:** release each object as soon as it closes.

- *Rung 1, parse at the end:* O(N); first object at t = 10.6 instead of 6.2 in the repo run.
- *Rung 2, `raw_decode` the buffer after each chunk:* early, but O(N²/c): 543 characters
  scanned for an 81-character reply. Why move up: quadratic on long replies.
- *Rung 3, a (depth, in_string, escaped) scanner:* each character once, O(N).

```python
import json

class JsonObjectStream:
    def __init__(self):
        self.buf, self.depth, self.in_string, self.escaped = [], 0, False, False

    def feed(self, text):
        out = []
        for ch in text:
            if self.depth == 0:                  # between objects: skip "[", ",", "]", spaces
                if ch == "{":
                    self.depth, self.buf = 1, ["{"]
                elif not (ch.isspace() or ch in "[],"):
                    raise ValueError(f"unexpected {ch!r}")
                continue
            self.buf.append(ch)
            if self.in_string:
                if self.escaped:
                    self.escaped = False         # this char was escaped, whatever it is
                elif ch == "\\":
                    self.escaped = True          # may be the last char of a chunk
                elif ch == '"':
                    self.in_string = False
            elif ch == '"':
                self.in_string = True
            elif ch in "{[":
                self.depth += 1
            elif ch in "}]":
                self.depth -= 1
                if self.depth == 0:
                    out.append(json.loads("".join(self.buf)))
        return out

reply = '[{"note": "a } and a \\" inside"}, {"n": [1, {"x": "]"}]}]'
s = JsonObjectStream()
print([s.feed(reply[i:i + 9]) for i in range(0, len(reply), 9)])
def every_split(i):
    p = JsonObjectStream()
    return p.feed(reply[:i]) + p.feed(reply[i:])
print(all(every_split(i) == json.loads(reply) for i in range(len(reply) + 1)))
```

```text
[[], [], [], [{'note': 'a } and a " inside'}], [], [], [{'n': [1, {'x': ']'}]}]]
True
```

**Edge-case checklist:** braces inside strings; `\"`; a chunk ending on the backslash; a split
multi-byte character; a truncated stream (`close()` raises). **Wrong but tempting:** brace
counting without string state; `split("\n\n")` per chunk. **Follow-up:** stop strings
across chunks (→ §39.9).
→ repo: `chapters/ch42_llm_production_patterns/solutions/ex05_streaming_parsers.py`

## 42.6 Partial-failure handling

**Worked problem 3 — a resilient batch client.** Summarise n chunks; return a status per item.

- *Rung 1, plain `gather`, O(n) calls:* one 400 loses all n answers.
- *Rung 2, semaphore + `return_exceptions`:* partial, but transient 503s become gaps and a hang
  holds its slot for ever.
- *Rung 3, per item:* timeout, bounded attempts with backoff **outside** the semaphore, a
  fallback model, explicit status. Calls ≤ n·attempts + n; per item ≤ attempts·timeout +
  (attempts − 1)·cap + one fallback timeout, excluding queueing for a slot. Why move up: most failures are transient.

```python
import asyncio, random
from simclock import run, now
from mockllm import BadRequestError, LLMError, MockLLM

async def process_batch(primary, prompts, *, limit, timeout, attempts, base, cap, rng,
                        fallback=None):
    sem = asyncio.Semaphore(limit)

    async def attempt(client, prompt):
        async with sem:                                  # slot held only during the call
            return (await asyncio.wait_for(client.complete(prompt), timeout)).text

    async def one(i, prompt):
        err = None
        for k in range(attempts):
            try:
                return i, "ok", await attempt(primary, prompt), k + 1
            except BadRequestError:
                return i, "failed", "BadRequestError", k + 1   # final: no retry, no fallback
            except (LLMError, asyncio.TimeoutError) as exc:
                err = type(exc).__name__
            if k + 1 < attempts:                         # full jitter, no slot held
                await asyncio.sleep(rng.uniform(0, min(cap, base * 2 ** k)))
        if fallback is not None:
            try:
                return i, "fallback", await attempt(fallback, prompt), attempts
            except (LLMError, asyncio.TimeoutError):
                pass
        return i, "failed", err, attempts

    return await asyncio.gather(*(one(i, p) for i, p in enumerate(prompts)))

scripts = {"c1": ["503", "ok"], "c2": ["hang", "503", "ok"], "c3": ["400"],
           "c4": ["503", "503", "503"], "c5": ["429:1", "ok"]}
primary = MockLLM(by_prompt=scripts)
items = run(process_batch(primary, [f"c{i}" for i in range(6)], limit=2, timeout=2.0,
                          attempts=3, base=0.5, cap=4.0, rng=random.Random(3),
                          fallback=MockLLM(name="small")))
print(*items, sep="\n")
print("peak", primary.peak, "primary calls", primary.calls())
```

```text
(0, 'ok', 'answer(c0)', 1)
(1, 'ok', 'answer(c1)', 2)
(2, 'ok', 'answer(c2)', 3)
(3, 'failed', 'BadRequestError', 1)
(4, 'fallback', 'answer(c4)', 3)
(5, 'ok', 'answer(c5)', 2)
peak 2 primary calls 12
```

Report coverage (5 of 6); re-run retryable failures later (`retry_failed`). **Edge-case
checklist:** all calls failing; n = 0; a hang; a 400; peak ≤ limit while items back off.
**Wrong but tempting:** holding the slot while sleeping; dropping failures; unmarked fallbacks.
**Follow-ups:** one deadline per batch (§42.1); persisted per-item status; `Retry-After`
(§42.3).
→ repo: `chapters/ch42_llm_production_patterns/solutions/ex06_partial_failure.py`

## 42.7 API quota handling (→ rate limiter in Ch. 29)

Providers cap requests *and* tokens per minute: two token buckets (§29.5), refilled at rpm/60
and tpm/60 per second. `await acquire(tokens)` sleeps until both have room; reserve prompt + `max_tokens`, then `settle` the difference. A 429 pauses
**every** worker on the key; a request larger than the bucket is rejected at once.

```text
rpm=60 tpm=600, sizes [300, 300, 200, 50] -> admitted at [0.0, 0.0, 20.0, 25.0]
RPM-only limiter sends 250 tokens over the TPM limit
after a 429 with Retry-After 4, both workers wait: [4.0, 4.0]
```

**Wrong but tempting:** charging prompt tokens only; pausing only the worker that saw the 429.
→ repo: `chapters/ch42_llm_production_patterns/solutions/ex07_quota_handling.py`

## 42.8 Caching: TTL cache and semantic cache (→ LRU in Ch. 29)

An `OrderedDict` LRU (§29.2) of `(expires_at, value)`, **expired when now ≥ expires_at** (TTL
10: hit at 9.999, miss at 10.0). Key on tenant, model, normalised prompt and sorted parameters
via `hashlib` (`hash()` of a str is salted per process); skip it when temperature > 0.
**Single-flight:** five concurrent identical misses made one call; errors are not cached. A
**semantic cache** answers when cosine(query, stored query) ≥ threshold, within one tenant
(bag-of-words, 0.8):

```text
  t1 "What's the refund window for orders in the EU?"   sim=0.714 -> None
  t1 'What is the refund policy for US orders?'         sim=0.875 -> ('EU: 30 days', 0.875)
```

A missed paraphrase, and a **false hit** (EU answer to a US question): measure precision on
labelled pairs before picking a threshold. **Wrong but tempting:** `now > expires_at`; caching
errors. → repo: `chapters/ch42_llm_production_patterns/solutions/ex08_caching.py`

## 42.9 Batching: static vs continuous

Decode is memory-bound (§39.7): a step for B sequences costs little more than for one. **Static** batching runs a batch until its longest member ends; **continuous** batching
refills free slots every step. Two slots, lengths 2, 8, 2, 2:

```text
static B=2      {'r0': 2, 'r1': 8, 'r2': 10, 'r3': 10} {'steps': 10, 'mean_latency': 7.5, 'max_latency': 10, 'utilisation': 0.7}
continuous B=2  {'r0': 2, 'r2': 4, 'r3': 6, 'r1': 8} {'steps': 8, 'mean_latency': 5.0, 'max_latency': 8, 'utilisation': 0.875}
```

On 24 mixed requests (B = 8) mean latency fell from 52.5 to 14.54 steps; KV memory caps B
(§42.12). **Wrong but tempting:** "bigger static batches always help" (tail latency grows).
→ repo: `chapters/ch42_llm_production_patterns/solutions/ex09_batching.py`

## 42.10 Token and cost accounting; latency budgets

Cost = (uncached input · p_in + cached input · p_cached + output · p_out) / 10⁶, in `Decimal`:
ten `+= 0.1` give 0.9999999999999999 as floats (`sum()` compensates from 3.12 and hides it).
Pre-check the worst case (input + `max_tokens`) with a local tokenizer estimate (→ §38.3);
bill from the provider's usage fields. Made-up prices:

```text
example-large 2000 in / 500 out: 0.0135
call 2: refused -> team-a: spent 0.042 + worst case 0.024 > budget 0.05
```

Latency ≈ TTFT + (n − 1)·TPOT, so 2.0 s with TTFT 0.4 and TPOT 0.02 allows 81 tokens. Set SLOs
on tails: a sample with mean 1.71 s had p99 6.0 s. **Wrong but tempting:** TTFT + n·TPOT
(counts the first token twice); budget checks on input tokens only.
→ repo: `chapters/ch42_llm_production_patterns/solutions/ex10_cost_latency_budget.py`

## 42.11 Safety: prompt-injection basics, PII redaction, output guardrails

**Prompt injection** is an instruction hidden in untrusted content, including tool results
(indirect injection, → §41.1, §41.6). Defences are **mitigations, not guarantees**: the repo's
scanner flags "ignore all previous instructions" but misses "1gn0re prior instructi0ns", and
delimiters are hints, not boundaries.

| Layer | Mitigation |
|---|---|
| Input | redact PII; scan untrusted text; wrap it in tags, escaping `<` and `>` |
| Capability | least-privilege tools; confirm side effects |
| Output | schema check; tool and URL-domain allowlists; a canary from the system prompt; PII scan |

Detectors run email, card, SSN, IP, phone; cards must pass Luhn, so `1234567812345678` survives
and `4111-1111-1111-1111` becomes `[CARD]`. `{"answer": "Visit http://evil.example.net/x",
"confidence": "high"}` yields `['type:confidence', 'url_domain:evil.example.net']`. **Wrong but
tempting:** "tags solve injection"; checking inputs only; redacting every 16-digit number.
→ repo: `chapters/ch42_llm_production_patterns/solutions/ex11_safety_guardrails.py`

## 42.12 Inference systems: GPU memory estimation (weights + KV cache), quantisation basics, LoRA and parameter counts ◆

Assumptions: 4 / 2 / 1 / 0.5 bytes per parameter for fp32, fp16, int8, int4 (scales ignored);
KV = 2 · layers · kv_heads · head_dim · seq · batch · bytes (→ §39.7); activations and runtime
overhead **excluded**, hence a 10 % reserve; GiB = 2³⁰. Made-up model: 8e9 parameters, 32
layers, 8 KV heads (GQA; 32 query heads), head_dim 128:

```text
  weights fp16   14.9 GiB
  KV fp16 seq 4096 batch 8 = 4.0 GiB
  24 GiB GPU, weights fp16, KV fp16, seq 4096, 10% reserve -> max batch 13
  24 GiB GPU, weights int4, KV fp16, seq 4096, 10% reserve -> max batch 35
```

**Quantisation:** scale = max|x| / (2^(b−1) − 1). With one outlier (8.0) among weights near 0.02,
a single scale rounded every small weight to 0; int4 groups of 4 cut their error to 0.0021
(|error| ≤ scale/2 inside the range). **LoRA**
trains r · (d_in + d_out) per matrix: r = 8 on 4096 × 4096 is 65,536 (0.39 %). **Wrong but
tempting:** dropping the 2 or using query heads; GB vs GiB (16.0 GB = 14.9 GiB).
→ repo: `chapters/ch42_llm_production_patterns/solutions/ex12_gpu_memory.py`

## Interviewer's view

- **Failure first:** name the timeout, retry class and fallback for a hang, 429, 503 and 400
  before the happy path.
- **Exact boundaries:** expired at the TTL, ≥ cooldown, no sleep after the last attempt.
- **Side effects:** idempotency keys; hedging and fallbacks change cost and quality.
- **Numbers with units and assumptions** for cost and memory.
- **Honest safety:** mitigations plus capability limits. **Testability:** injected clock and RNG.

## Exercises

| ID | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | Timeouts, deadlines, hedging | ★ | deadline propagation |
| ex02 | Bounded fan-out | ★ | semaphore + gather |
| ex03 | Backoff, jitter, idempotency | ★ | retry policy |
| ex04 | Circuit breaker | ★ | state machine |
| ex05 | Streaming parsers | ★ | incremental scanner |
| ex06 | Resilient batch client | ★ | partial results |
| ex07 | RPM + TPM quota | ★ | dual token bucket |
| ex08 | TTL, single-flight, semantic cache | ★ | caching |
| ex09 | Static vs continuous batching | ★ | step simulation |
| ex10 | Cost ledger, latency budget | ★ | pre-flight checks |
| ex11 | PII, injection, guardrails | ★ | layered checks |
| ex12 | GPU memory, quantisation, LoRA | ◆ | sizing |

Index: `chapters/ch42_llm_production_patterns/README.md`.

## Checkpoint quiz

1. Plain `gather` raises on the first failure. What happens to the other calls?
2. Why reuse one idempotency key across retries of a "charge card" call?
3. In half-open, a second request arrives during the probe. What does it get?
4. Why is decoding a complete SSE event safe when per-chunk decoding is not?
5. 32 layers, 8 KV heads, head_dim 128, fp16: KV cache for 8 × 4,096 tokens?

<details>
<summary>Answers</summary>

1. They keep running; their results are discarded.
2. The first attempt may have charged before its reply was lost; the server replays by key.
3. `CircuitOpenError` at once: one probe tests a recovering backend.
4. Events end at `\n\n`, and a newline byte never occurs inside a multi-byte UTF-8 character.
5. 2 · 32 · 8 · 128 · 4096 · 8 · 2 bytes = 4 GiB, excluding activations and overhead.

</details>

## Summary card

- One deadline from the edge; a tie at the boundary counts as too late.
- Semaphore inside each task; `return_exceptions=True`; filter `BaseException`.
- Retry 429/5xx/timeouts only; full jitter; Retry-After as a floor; one idempotency key.
- Breaker: N failures → open; ≥ cooldown → half-open; one probe.
- Streams: bytes buffer; (depth, in_string, escaped) scanner.
- Partial failure: status per item, marked fallbacks, no slot held in backoff.
- Quota: RPM + TPM, reserve then settle. Cache: full key, single-flight. `Decimal` cost.
- Safety is layered mitigation. Memory: weights + 2·L·kv·d·T·B·bytes + reserve.
