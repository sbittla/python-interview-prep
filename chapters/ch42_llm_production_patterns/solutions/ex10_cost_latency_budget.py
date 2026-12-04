"""
Exercise 10 — Token and Cost Accounting; Latency Budgets             [Tier: ★ Core]
Chapter 42 · Pattern: exact money arithmetic + pre-flight budget checks · Target time: 30 min

Problem
-------
Prices are per million tokens and differ for input, cached input and output. The model names
and prices below are **made-up examples**, not any provider's real price list.

1. ``call_cost(model, input_tokens, output_tokens, cached_tokens=0) -> Decimal`` (dollars):
   ``cached_tokens`` of the input are billed at the cached rate, the rest at the input rate.
2. ``Ledger(budgets)``: ``check(tenant, model, input_tokens, max_tokens)`` raises
   ``BudgetExceeded`` if the tenant's spend plus the **worst case** of this call (every one of
   ``max_tokens`` generated) would exceed its budget; ``record(...)`` adds the actual cost.
   A call that lands exactly on the budget is allowed.
3. Latency: ``latency(ttft, tpot, n) = ttft + (n − 1) · tpot`` for n ≥ 1 output tokens (the
   first token arrives at TTFT, each later one TPOT apart); ``max_tokens_within(budget, ttft,
   tpot)`` is the largest n that fits (0 if even the first token is late).
4. ``percentile(values, p)``: nearest-rank percentile (the ⌈p/100 · n⌉-th smallest value).

Examples
--------
>>> call_cost("example-large", 2000, 500)
Decimal('0.0135')
>>> max_tokens_within(2.0, ttft=0.4, tpot=0.02)
81

Constraints
-----------
- Token counts are non-negative integers; ``cached_tokens <= input_tokens``.

Approach ladder
---------------
1. Brute force — estimate cost as tokens × one float price after the fact. Output tokens are
   usually priced several times higher than input (5× in these example prices), and
   repeated float additions drift. O(1) per call, but no control.
   Why move up: you learn about overspend on the invoice.
2. Improved   — exact ``Decimal`` per-call cost by token class, summed per tenant. Correct
   reports, but a runaway tenant is noticed only after the money is spent.
3. Optimal    — pre-flight check against the worst case (input + ``max_tokens``), record the
   actual usage afterwards, and derive ``max_tokens`` from the latency budget. O(1) per call,
   O(tenants) memory.

Follow-ups
----------
- Count tokens with the model's tokenizer (→ §38.1); characters/4 is only a rough estimate,
  and it varies by language.
- Attribute cost per feature and per tenant; alert on spend rate, not only totals.
- Mean latency hides the tail: set SLOs on p95/p99 TTFT and TPOT.

Wrong-but-tempting
------------------
- Checking the budget with input tokens only (the output is the expensive part).
- ``float`` money accumulated with ``+=``: ten ``+= 0.1`` give 0.9999999999999999. (``sum()``
  of floats is compensated from Python 3.12, so it hides the drift; a running ledger does not.)
- ``latency = ttft + n · tpot`` (counts the first token twice).
- Averaging percentiles across servers: the mean of p95s is not the fleet p95.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Price:
    input: Decimal          # dollars per million tokens
    cached_input: Decimal
    output: Decimal


PRICES = {                  # made-up example prices
    "example-large": Price(Decimal("3.00"), Decimal("0.30"), Decimal("15.00")),
    "example-small": Price(Decimal("0.25"), Decimal("0.025"), Decimal("1.25")),
}
MILLION = Decimal(1_000_000)


class BudgetExceeded(Exception):
    pass


def call_cost(model: str, input_tokens: int, output_tokens: int, cached_tokens: int = 0) -> Decimal:
    if not 0 <= cached_tokens <= input_tokens or output_tokens < 0:
        raise ValueError("need 0 <= cached_tokens <= input_tokens and output_tokens >= 0")
    p = PRICES[model]
    total = ((input_tokens - cached_tokens) * p.input + cached_tokens * p.cached_input
             + output_tokens * p.output) / MILLION
    return total.normalize() if total else Decimal("0")


class Ledger:
    def __init__(self, budgets: dict[str, Decimal]) -> None:
        self.budgets = budgets
        self.spent: dict[str, Decimal] = {t: Decimal("0") for t in budgets}
        self.tokens: dict[str, list[int]] = {t: [0, 0] for t in budgets}   # [input, output]

    def check(self, tenant: str, model: str, input_tokens: int, max_tokens: int) -> Decimal:
        worst = call_cost(model, input_tokens, max_tokens)
        if self.spent[tenant] + worst > self.budgets[tenant]:
            raise BudgetExceeded(f"{tenant}: spent {self.spent[tenant]} + worst case {worst} "
                                 f"> budget {self.budgets[tenant]}")
        return worst

    def record(self, tenant: str, model: str, input_tokens: int, output_tokens: int,
               cached_tokens: int = 0) -> Decimal:
        cost = call_cost(model, input_tokens, output_tokens, cached_tokens)
        self.spent[tenant] += cost
        self.tokens[tenant][0] += input_tokens
        self.tokens[tenant][1] += output_tokens
        return cost


def latency(ttft: float, tpot: float, n: int) -> float:
    if n < 1:
        raise ValueError("n >= 1")
    return round(ttft + (n - 1) * tpot, 9)


def max_tokens_within(budget: float, ttft: float, tpot: float) -> int:
    if budget < ttft:
        return 0
    return 1 + math.floor(round((budget - ttft) / tpot, 9))


def percentile(values: list[float], p: float) -> float:
    if not values or not 0 < p <= 100:
        raise ValueError("need values and 0 < p <= 100")
    s = sorted(values)
    return s[math.ceil(p / 100 * len(s)) - 1]


def main() -> None:
    print("example-large 2000 in / 500 out:", call_cost("example-large", 2000, 500))
    print("same with 1500 cached          :", call_cost("example-large", 2000, 500, 1500))
    print("example-small 2000 in / 500 out:", call_cost("example-small", 2000, 500))
    f, d = 0.0, Decimal("0")
    for _ in range(10):                                 # a running ledger adds one call at a time
        f += 0.1
        d += Decimal("0.1")
    print(f"ten += 0.1: float {f!r}, Decimal {d}")

    ledger = Ledger({"team-a": Decimal("0.05")})
    for i, (inp, out) in enumerate([(3000, 800), (3000, 800), (3000, 800)]):
        try:
            worst = ledger.check("team-a", "example-large", inp, max_tokens=1000)
            cost = ledger.record("team-a", "example-large", inp, out)
            print(f"call {i}: worst case {worst}, actual {cost}, spent {ledger.spent['team-a']}")
        except BudgetExceeded as exc:
            print(f"call {i}: refused -> {exc}")

    print("\nlatency(ttft=0.4, tpot=0.02, n=81) =", latency(0.4, 0.02, 81))
    print("max tokens in a 2.0 s budget:", max_tokens_within(2.0, 0.4, 0.02),
          "| budget 0.3 s:", max_tokens_within(0.3, 0.4, 0.02))
    lat = [0.8, 0.9, 0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 2.4, 6.0]
    print("mean", round(sum(lat) / len(lat), 2), "p50", percentile(lat, 50),
          "p90", percentile(lat, 90), "p99", percentile(lat, 99))


if __name__ == "__main__":
    main()
