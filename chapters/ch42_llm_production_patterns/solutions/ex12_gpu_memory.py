"""
Exercise 12 — Inference Sizing: Weights + KV Cache, Quantisation, LoRA   [Tier: ◆ Extended]
Chapter 42 · Pattern: back-of-envelope arithmetic, stated assumptions · Target time: 30 min

Problem
-------
All model configurations here are **made-up example models**, not claims about real ones.
Assumptions (state them in an interview too):

- bytes per parameter: fp32 4, fp16/bf16 2, int8 1, int4 0.5 (scales and zero-points of a
  quantised model add a little; ignored here);
- KV cache bytes = 2 (K and V) · layers · kv_heads · head_dim · seq · batch · bytes_per_element;
- the estimate **excludes activations, temporary buffers, CUDA context and fragmentation**,
  which is why ``max_batch`` keeps a ``reserve`` fraction of the GPU free;
- GiB = 2^30 bytes.

Write:

1. ``weight_bytes(n_params, dtype)`` and ``kv_cache_bytes(cfg, seq, batch, dtype)``.
2. ``max_batch(gpu_gib, cfg, weight_dtype, kv_dtype, seq, reserve=0.1)``: the largest batch of
   ``seq``-token sequences whose KV cache fits next to the weights in ``(1 − reserve)`` of the
   GPU; 0 if the weights alone do not fit.
3. ``lora_params(d_in, d_out, r) = r · (d_in + d_out)`` (A is r × d_in, B is d_out × r) and
   ``lora_for_model(cfg, r, targets)`` summed over the attention projections q, k, v, o of every
   layer (k and v project to ``kv_heads · head_dim``).
4. ``quantize(values, bits, group=None)``: symmetric quantisation with
   ``scale = max|x| / (2^(bits−1) − 1)`` per group (whole tensor if ``group`` is None),
   ``q = round(x / scale)``; return the dequantised values. An all-zero group uses scale 1.

Examples
--------
>>> gib(weight_bytes(8e9, "fp16"))
14.9
>>> gib(kv_cache_bytes(EXAMPLE_8B, seq=4096, batch=1, dtype="fp16"))
0.5

Constraints
-----------
- dtypes: fp32, fp16, bf16, int8, int4. ``1 <= r``; ``2 <= bits <= 8``.

Approach ladder
---------------
1. Brute force — "8 B parameters ≈ 8 GB": forgets bytes per parameter (fp16 is 2×) and the
   KV cache. Why move up: off by 2× before serving a single request.
2. Improved   — weights × bytes per parameter. O(1). Ignores the KV cache, which grows linearly
   with batch · seq and can exceed the weights. Why move up: it decides the batch size.
3. Optimal    — weights + KV cache (formula above) + a reserve for what the formula excludes,
   solved for the unknown (max batch, max context, or GPUs needed). O(1).

Follow-ups
----------
- GQA/MQA divide the KV cache by heads / kv_heads (→ §39.7); an int8 KV cache halves it again.
- Weight-only int4 cuts weight memory 4× versus fp16 but adds rounding error; outliers make a
  per-tensor scale coarse, so real schemes use per-channel or per-group scales.
- LoRA trains r · (d_in + d_out) parameters per adapted matrix instead of d_in · d_out; the
  frozen base model still has to fit in memory (QLoRA keeps it in 4-bit).

Wrong-but-tempting
------------------
- Forgetting the factor 2 (K *and* V) or using query heads instead of kv_heads.
- Mixing GB (10^9) and GiB (2^30): 7.4 % apart at this scale.
- Treating the estimate as exact: activations and fragmentation are real, keep headroom.
- One scale for a tensor with a large outlier: every small weight rounds to 0.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

BYTES = {"fp32": 4.0, "fp16": 2.0, "bf16": 2.0, "int8": 1.0, "int4": 0.5}
GIB = 2 ** 30


@dataclass(frozen=True)
class ModelConfig:
    name: str
    n_params: float
    layers: int
    hidden: int
    heads: int
    kv_heads: int
    head_dim: int


EXAMPLE_8B = ModelConfig("example-8b (made up)", 8e9, layers=32, hidden=4096, heads=32,
                         kv_heads=8, head_dim=128)
EXAMPLE_13B_MHA = ModelConfig("example-13b-mha (made up)", 13e9, layers=40, hidden=5120,
                              heads=40, kv_heads=40, head_dim=128)


def gib(n_bytes: float) -> float:
    return round(n_bytes / GIB, 2)


def weight_bytes(n_params: float, dtype: str) -> float:
    return n_params * BYTES[dtype]


def kv_cache_bytes(cfg: ModelConfig, seq: int, batch: int, dtype: str) -> float:
    return 2 * cfg.layers * cfg.kv_heads * cfg.head_dim * seq * batch * BYTES[dtype]


def max_batch(gpu_gib: float, cfg: ModelConfig, weight_dtype: str, kv_dtype: str, seq: int,
              reserve: float = 0.1) -> int:
    free = gpu_gib * GIB * (1 - reserve) - weight_bytes(cfg.n_params, weight_dtype)
    if free <= 0:
        return 0
    return math.floor(free / kv_cache_bytes(cfg, seq, 1, kv_dtype))


def lora_params(d_in: int, d_out: int, r: int) -> int:
    if r < 1:
        raise ValueError("r >= 1")
    return r * (d_in + d_out)


def lora_for_model(cfg: ModelConfig, r: int, targets: tuple[str, ...] = ("q", "k", "v", "o")) -> int:
    q_dim, kv_dim = cfg.heads * cfg.head_dim, cfg.kv_heads * cfg.head_dim
    shapes = {"q": (cfg.hidden, q_dim), "k": (cfg.hidden, kv_dim), "v": (cfg.hidden, kv_dim),
              "o": (q_dim, cfg.hidden)}
    return cfg.layers * sum(lora_params(*shapes[t], r) for t in targets)


def quantize(values: list[float], bits: int, group: int | None = None) -> list[float]:
    if not 2 <= bits <= 8:
        raise ValueError("2 <= bits <= 8")
    qmax = 2 ** (bits - 1) - 1
    size = group or max(len(values), 1)
    out: list[float] = []
    for start in range(0, len(values), size):
        chunk = values[start:start + size]
        scale = max(abs(v) for v in chunk) / qmax or 1.0
        out += [max(-qmax, min(qmax, round(v / scale))) * scale for v in chunk]
    return out


def max_abs_error(a: list[float], b: list[float]) -> float:
    return max((abs(x - y) for x, y in zip(a, b)), default=0.0)


def main() -> None:
    print("Assumptions: bytes/param", BYTES, "| KV = 2·L·kv_heads·head_dim·seq·batch·bytes |",
          "excludes activations and overhead | GiB = 2^30")
    for cfg in (EXAMPLE_8B, EXAMPLE_13B_MHA):
        per_tok = kv_cache_bytes(cfg, 1, 1, "fp16")
        print(f"\n{cfg.name}: KV per token fp16 = {per_tok / 1024:g} KiB")
        for dt in ("fp16", "int8", "int4"):
            print(f"  weights {dt:<4} {gib(weight_bytes(cfg.n_params, dt)):>6} GiB")
        print(f"  KV fp16 seq 4096 batch 8 = {gib(kv_cache_bytes(cfg, 4096, 8, 'fp16'))} GiB")
        for gpu, wd in ((24, "fp16"), (24, "int4"), (80, "fp16")):
            print(f"  {gpu} GiB GPU, weights {wd}, KV fp16, seq 4096, 10% reserve -> "
                  f"max batch {max_batch(gpu, cfg, wd, 'fp16', 4096)}")

    print("\nGB vs GiB for 8e9 fp16 weights:", 8e9 * 2 / 1e9, "GB =", gib(8e9 * 2), "GiB")
    full = EXAMPLE_8B.hidden * EXAMPLE_8B.hidden
    print(f"LoRA r=8 on one 4096x4096 matrix: {lora_params(4096, 4096, 8):,} trainable "
          f"vs {full:,} ({lora_params(4096, 4096, 8) / full:.2%})")
    total = lora_for_model(EXAMPLE_8B, 16)
    print(f"LoRA r=16 on q,k,v,o of example-8b: {total:,} params "
          f"({total / EXAMPLE_8B.n_params:.3%} of 8e9)")

    w = [0.01, -0.02, 0.015, 0.03, -0.01, 0.02, -0.025, 8.0]       # one outlier
    for bits, group in ((8, None), (4, None), (4, 4)):
        deq = quantize(w, bits, group)
        small = [round(x, 4) for x in deq[:4]]
        print(f"int{bits} group={group}: first four -> {small}, their max error "
              f"{max_abs_error(w[:4], deq[:4]):.4f}, outlier -> {deq[7]:g}")


if __name__ == "__main__":
    main()
