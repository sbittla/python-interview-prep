import math

import pytest

GIB = 2 ** 30


def test_bytes_per_param(load):
    m = load("ex12_gpu_memory")
    assert m.weight_bytes(8e9, "fp16") == 16e9
    assert m.weight_bytes(8e9, "fp32") == 32e9
    assert m.weight_bytes(8e9, "int8") == 8e9
    assert m.weight_bytes(8e9, "int4") == 4e9
    assert m.gib(m.weight_bytes(8e9, "fp16")) == 14.9


def test_kv_formula(load):
    m = load("ex12_gpu_memory")
    cfg = m.EXAMPLE_8B
    assert m.kv_cache_bytes(cfg, 1, 1, "fp16") == 2 * 32 * 8 * 128 * 2 == 131072
    assert m.kv_cache_bytes(cfg, 4096, 1, "fp16") == 0.5 * GIB
    assert m.kv_cache_bytes(cfg, 4096, 8, "fp16") == 4 * GIB
    assert m.kv_cache_bytes(cfg, 4096, 8, "int8") == 2 * GIB
    assert m.kv_cache_bytes(cfg, 0, 8, "fp16") == 0


def test_gqa_vs_mha_ratio(load):
    m = load("ex12_gpu_memory")
    mha = m.ModelConfig("x", 1e9, 32, 4096, 32, 32, 128)
    gqa = m.ModelConfig("x", 1e9, 32, 4096, 32, 8, 128)
    assert m.kv_cache_bytes(mha, 100, 3, "fp16") == 4 * m.kv_cache_bytes(gqa, 100, 3, "fp16")


def test_max_batch(load):
    m = load("ex12_gpu_memory")
    cfg = m.EXAMPLE_8B
    expected = math.floor((24 * GIB * 0.9 - 16e9) / (0.5 * GIB))
    assert m.max_batch(24, cfg, "fp16", "fp16", 4096) == expected == 13
    assert m.max_batch(24, m.EXAMPLE_13B_MHA, "fp16", "fp16", 4096) == 0   # weights don't fit
    assert m.max_batch(24, cfg, "int4", "fp16", 4096) == 35
    assert m.max_batch(24, cfg, "fp16", "int8", 4096) == 26             # floor(26.8)


def test_lora_counts(load):
    m = load("ex12_gpu_memory")
    assert m.lora_params(4096, 4096, 8) == 65536
    assert m.lora_params(4096, 1024, 16) == 16 * 5120
    per_layer = 16 * ((4096 + 4096) + (4096 + 1024) * 2 + (4096 + 4096))
    assert m.lora_for_model(m.EXAMPLE_8B, 16) == 32 * per_layer == 13_631_488
    assert m.lora_for_model(m.EXAMPLE_8B, 16, ("q",)) == 32 * 16 * 8192
    with pytest.raises(ValueError):
        m.lora_params(10, 10, 0)


def test_quantize_error_bound(load):
    m = load("ex12_gpu_memory")
    w = [0.5, -1.0, 0.25, 0.75, -0.3]
    for bits in (8, 4):
        deq = m.quantize(w, bits)
        scale = 1.0 / (2 ** (bits - 1) - 1)
        assert m.max_abs_error(w, deq) <= scale / 2 + 1e-12
    assert m.quantize([0.0, 0.0], 8) == [0.0, 0.0]
    assert m.quantize([], 8) == []
    assert m.quantize([-1.0, 1.0], 8) == [-1.0, 1.0]


def test_outlier_and_groups(load):
    m = load("ex12_gpu_memory")
    w = [0.01, -0.02, 0.015, 0.03, -0.01, 0.02, -0.025, 8.0]
    assert m.quantize(w, 4)[:4] == [0.0, 0.0, 0.0, 0.0]               # one scale: all round to 0
    grouped = m.quantize(w, 4, group=4)
    assert m.max_abs_error(w[:4], grouped[:4]) <= 0.03 / 7 / 2 + 1e-12
    with pytest.raises(ValueError):
        m.quantize(w, 1)
