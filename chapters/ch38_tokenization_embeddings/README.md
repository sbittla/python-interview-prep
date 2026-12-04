# Chapter 38 — Tokenisation and Embeddings

Manuscript: `manuscript/ch38_tokenization_embeddings.md`. NumPy + standard library only: no
tokenizer libraries, no downloads. `data/corpus.txt` is a small, made-up English corpus (166
lines) used for BPE training, co-occurrence vectors and the search demo.

| # | Exercise | Tier | Pattern | Rungs implemented | Section |
|---|---|---|---|---|---|
| 01 | [Character and word tokenizers](solutions/ex01_char_word_tokenizers.py) | ★ | vocabulary + encode/decode | dict lookups; OOV rate; char vs word length | 38.1 |
| 02 | [Train a byte-level BPE tokenizer](solutions/ex02_bpe_train.py) | ★ | greedy pair merging | every occurrence (`train_bpe_naive`) → distinct pre-tokens (`train_bpe`); documented tie-break | 38.2 |
| 03 | [BPE encode/decode round trip](solutions/ex03_bpe_encode_decode.py) | ★ | rank-ordered merging | replay all merges → lowest-rank pair; longest-match shown as the wrong rung; streaming UTF-8 decoder | 38.2 |
| 04 | [Token budgets and truncation](solutions/ex04_token_budget.py) | ★ | head/tail/middle-out, recency packing | drop-oldest-and-recount O(n²) → one backward pass O(n) | 38.3 |
| 05 | [Hashed bag-of-words embeddings](solutions/ex05_hashed_embeddings.py) | ★ | signed feature hashing | vocabulary count vectors → hashed n-grams; blake2b vs crc32 collisions | 38.4 |
| 06 | [Co-occurrence + PPMI + SVD word vectors](solutions/ex06_cooccurrence_svd.py) | ◆ | count-based embeddings | raw counts → PPMI → truncated SVD; precision@4 per rung | 38.4 |
| 07 | [Cosine, dot product, normalisation](solutions/ex07_cosine_similarity.py) | ★ | vectorised similarity | pairwise loops → normalise + one matmul; zero vectors | 38.5 |
| 08 | [Top-K similarity search](solutions/ex08_topk_similarity_search.py) | ★ | partition + deterministic ties | full sort → `np.partition` → batched matmul → streaming k-heap | 38.6 |
| 09 | [Embedding layer forward/backward](solutions/ex09_embedding_layer.py) | ★ | gather / scatter-add | one-hot matmul → gather; `np.add.at` vs buggy `+=`; padding row; masked mean pool | 38.7 |
| 10 | [WordPiece longest-match, [UNK], byte fallback](solutions/ex10_wordpiece_byte_fallback.py) | ◆ | greedy longest prefix / trie | substring loop → trie walk; byte fallback round trip | 38.1, 38.2 |

Tests cover round trips on arbitrary text (unicode, whitespace, empty strings, random
strings), merge order and tie-breaking, budget edge cases (0, 1, 2, exact fit, system-only
overflow, no holes in the dialogue), zero vectors in cosine and search, ties at the k-th
place, seeded initialisation and cross-process hash stability. Key tests were
mutation-checked: flipping the BPE tie-break, picking the highest-rank merge first,
`dW[ids] += g`, bare `argpartition` for top-k, skipping over a long turn, and removing the
zero-norm guard each make at least one test fail.

## How to run

```bash
OPENBLAS_NUM_THREADS=4 PYTHONIOENCODING=utf-8 .venv/Scripts/python chapters/ch38_tokenization_embeddings/solutions/ex03_bpe_encode_decode.py
.venv/Scripts/python -m pytest chapters/ch38_tokenization_embeddings                     # reference solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch38_tokenization_embeddings    # your stubs
.venv/Scripts/python tools/run_all.py --chapter 38                                       # regenerate outputs/
```

Work in `exercises/`. Stubs raise `NotImplementedError` and list the rungs to implement
instead of the full approach ladder. A few helpers are given complete: `word_split`,
`pretokenize`, `count_tokens`/`message_cost`, `expected_collision_rate`, ex06 `tokenize`,
ex08 `_check`/`l2_normalize`, and the ex09 `Embedding.__init__`/`_check`/`sgd_step`.
ex03 imports ex02 and ex08 imports ex05 from the same folder, so do those first. Compare
with `solutions/`; expected program output is in `outputs/`.
