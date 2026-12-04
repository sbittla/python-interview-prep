# Chapter 38. Tokenisation and Embeddings

★ Core · Track L (M optional) · Study time ≈ 6 h · Prerequisites: Ch. 33 (NumPy), §15.4 (top-K)

**Learning objectives**

- Train byte-level BPE, encode in learned-merge order, prove lossless round trips.
- Fit prompts into a token budget.
- Explain embeddings; rank by cosine with tie-safe top-K.
- Implement an embedding layer's forward and backward.

> **Recognise it**
>
> | You hear | Reach for |
> |---|---|
> | "implement BPE", "emoji cost more" | §38.1–§38.2 |
> | "prompt too long" | budgets (§38.3) |
> | "similar documents" | normalise + matmul + top-K (§38.5–§38.6) |
> | "why `np.add.at`" | embedding layer (§38.7) |

Attention: → Ch. 39. Retrieval: → Ch. 40. Cost: → §42.10.

## 38.1 Why tokenisation matters; characters vs words vs subwords

The tokeniser fixes V (table and softmax size), the length T (attention grows with T²,
→ §39.1) and the bill. Repo corpus:

| Granularity | Vocabulary | Sequence | Unknowns |
|---|---|---|---|
| Characters | 29 | 42 tokens for a 7-word line | unseen characters only |
| Words (min_freq 2) | 116 (unbounded) | 7 | 4 of 8 in a new sentence |
| Subwords (BPE) | chosen: 256 + merges | between | none with a byte base |

Subwords keep frequent words whole and split rare ones (`" dinner"` → `" d|in|n|er"`), so
letter counting is hard and emoji or rare scripts cost more tokens per character.

**Unknowns.** WordPiece-style tokenisers use *greedy longest match* with `##` continuations:

| Input (repo vocabulary) | Classic BERT-style | Byte fallback |
|---|---|---|
| `playé` | `[UNK]` (whole word) | `play <0xC3> <0xA9>`, decodes back |

Greedy is not fewest pieces: `abcd` becomes `ab ##c ##d` though `a ##bcd` exists. Rung 1 tests
substrings longest-first, O(n²) lookups per word; rung 2 walks a trie, O(n·L).
→ repo: `chapters/ch38_tokenization_embeddings/solutions/ex01_char_word_tokenizers.py`,
`chapters/ch38_tokenization_embeddings/solutions/ex10_wordpiece_byte_fallback.py`

## 38.2 Byte-pair encoding: train a BPE tokeniser from scratch (lab)

**Worked problem 1 — Train.** From 256 bytes, repeatedly merge the most frequent pair
into a new id. Pre-tokenise first (leading space attached, GPT-2-style) so merges
never cross words. **Tie rule:** highest count, then smallest `(a, b)`; never `Counter`
(insertion) order.

*Rung 1* recounts every pre-token occurrence per merge: O(M·N), M merges, N bytes. *Rung 2*
(below) counts distinct pre-tokens once, weighted: O(M·U) (6,231 corpus bytes → 143
pre-tokens), same merges. *Rung 3* updates only words holding the merged pair.

```python
import re
from collections import Counter

PRETOKEN = re.compile(r" ?[A-Za-z]+| ?[0-9]+| ?[^\sA-Za-z0-9]+|\s+")

def merge_ids(ids, pair, new_id):              # left to right
    out, i = [], 0
    while i < len(ids):
        if ids[i:i + 2] == pair:
            out.append(new_id); i += 2
        else:
            out.append(ids[i]); i += 1
    return tuple(out)

def train_bpe(text, num_merges):
    words = Counter(tuple(w.encode("utf-8")) for w in PRETOKEN.findall(text))
    vocab = {i: bytes([i]) for i in range(256)}           # byte base
    merges = []
    for step in range(num_merges):
        pairs = Counter()
        for ids, freq in words.items():
            for p in zip(ids, ids[1:]):
                pairs[p] += freq
        if not pairs:
            break
        best = max(pairs, key=lambda p: (pairs[p], -p[0], -p[1]))   # tie: smallest pair
        if pairs[best] < 2:
            break
        merges.append(best)
        vocab[256 + step] = vocab[best[0]] + vocab[best[1]]
        words = Counter({merge_ids(w, best, 256 + step): f for w, f in words.items()})
    return merges, vocab

merges, vocab = train_bpe("aaab aaab", 5)
print([vocab[256 + k] for k in range(len(merges))])
merges, vocab = train_bpe("low lower lowest slow slower newest widest", 8)
print([vocab[256 + k] for k in range(len(merges))])
```

```text
[b'aa', b'ab', b'aaab']
[b'lo', b'low', b'es', b'est', b' s', b' low', b'er', b' slow']
```

Step 2 of "aaab aaab" ties `(aa, a)` with `(a, b)`; `(97, 98)` is smaller, so `ab` wins.
**Edge cases:** empty corpus; all pairs unique (stop); overlapping `aaa`; multi-byte characters;
excess merges. **Follow-ups:** why a byte base? How does V trade sequence length against table size?

**Worked problem 2 — Encode, decode.** Replay training: in each pre-token, merge the present
pair of **lowest rank** (earliest learned), repeat. Rung 1 applies all M merges to every piece,
O(M·n); rung 2 inspects only present pairs, O(n²) per short piece (cache pieces).

```python
# learned, in order, by train_bpe("low lower lowest slow slower newest widest", 8)
merges = [(108, 111), (256, 119), (101, 115), (258, 116), (32, 115), (32, 257), (101, 114), (260, 257)]
rank = {p: k for k, p in enumerate(merges)}
vocab = {i: bytes([i]) for i in range(256)}
for k, (a, b) in enumerate(merges):
    vocab[256 + k] = vocab[a] + vocab[b]

def encode_piece(piece):
    ids = list(piece.encode("utf-8"))
    while len(ids) > 1:
        r, i = min((rank.get(p, len(rank)), i) for i, p in enumerate(zip(ids, ids[1:])))
        if r == len(rank):               # no learned pair left
            break
        ids[i:i + 2] = [256 + r]         # merge the EARLIEST-learned pair present
    return ids

def decode(ids):
    return b"".join(vocab[i] for i in ids).decode("utf-8", errors="replace")

for s in [" slowest", " lowers", "🙂", ""]:
    ids = encode_piece(s)
    print(repr(s), [vocab[i] for i in ids], decode(ids) == s)
```

```text
' slowest' [b' slow', b'est'] True
' lowers' [b' low', b'er', b's'] True
'🙂' [b'\xf0', b'\x9f', b'\x99', b'\x82'] True
'' [] True
```

**Wrong but tempting:** greedy longest match over the BPE vocabulary (round-trips, but gives
`" d|in|ne|r"`, never seen in training); merges in reverse order (`" after"` →
`" a|f|t|er"`, not one token); `bytes.decode` per token (four `�` for one emoji; stream with
`codecs.getincrementaldecoder`). **Edge cases:** empty string, unseen scripts, whitespace runs,
unknown id (raise). **Follow-ups:** why cache pieces? How would a heap of candidate pairs
make encoding O(n log n)?
→ repo: `chapters/ch38_tokenization_embeddings/solutions/ex02_bpe_train.py`,
`chapters/ch38_tokenization_embeddings/solutions/ex03_bpe_encode_decode.py`

## 38.3 Token budgeting and truncation strategies

Budget = window − output reserve, counted with the *target model's* tokeniser.

| Strategy | Keeps |
|---|---|
| head / tail | first / last B (documents / logs) |
| middle-out | ⌈(B−1)/2⌉ head + "…" + rest from the tail |
| recency | system prompt + newest turns that fit (chat) |

Repo (24-token traceback, B = 9; turns cost 14, 9, 16, 14, 15, 14; reserve 16):

```text
  middle budget=9: Traceback : file a … ValueError : bad input
window= 60 reserve=16 -> kept 3 msgs, 43 tokens: ['system:0', 'assistant:4', 'user:5']
```

Rung 1 drops the oldest turn and recounts, O(n²); rung 2 walks newest-first, O(n), and
**stops** at the first misfit: skipping it (or a token-maximising knapsack) can leave a
reply without its question. **Wrong but tempting:** `text[:budget]`; no output reserve. **Edge
cases:** B = 0, 1, 2; exact fit; system prompt alone over budget. Chunk packing: → §40.8.
→ repo: `chapters/ch38_tokenization_embeddings/solutions/ex04_token_budget.py`

## 38.4 Embeddings: what they represent

An embedding's geometry reflects similarity as defined by how it was built:

| Method | Captures | Repo result |
|---|---|---|
| hashed words + trigrams | overlap, typos | repairs/repaired pair 0.515 (word counts 0.169) |
| co-occurrence + PPMI | shared contexts | category precision@4 0.925 (raw 0.800) |
| + truncated SVD | compressed | 0.738 at k = 12, 0.863 at k = 48 |

SVD here *costs* precision; it buys size (113 → k dims). These vectors are
*static*; transformer layers make them *contextual*, and trained encoders capture paraphrase
(→ Ch. 39). Hashing needs a stable, well-mixed hash: `hash()` is salted per process. On keys
`word0`…`word199` at D = 1024, the share of keys in a shared bucket is 0.000 for `zlib.crc32`
vs 0.200 for blake2b; a random hash expects 0.177. crc32 is linear, so structured keys collide
in a pattern, not at chance (0.360 vs 0.541 expected at D = 256).
→ repo: `chapters/ch38_tokenization_embeddings/solutions/ex05_hashed_embeddings.py`,
`chapters/ch38_tokenization_embeddings/solutions/ex06_cooccurrence_svd.py`

## 38.5 Cosine similarity, dot product, normalisation (lab)

cos(a, b) = a·b / (‖a‖‖b‖) ignores length; the dot product does not. For unit vectors
‖a − b‖² = 2 − 2cos, so all three rankings agree: normalise stored vectors once and each query
is one matmul (→ §33.9). Scaling the query by c > 0 keeps its ranking but changes
thresholds (repo: 0 vs 3 scores above 0.8 after ×10). Use raw dot only if the model was
trained for it. **Pitfalls:** zero vector (return 0, not NaN); `axis=0` normalises features,
not vectors; no `keepdims=True` (square input: silently wrong); float error gives
cos(v, v) = 1.0000000000000002 for v = [1, 1, 1], so clip before `arccos` (else NaN). Interviewers use it to test
vectorising and degenerate input.
→ repo: `chapters/ch38_tokenization_embeddings/solutions/ex07_cosine_similarity.py`

## 38.6 Top-K similarity search with NumPy (lab)

**Worked problem 3 — Cosine top-K.** *Rung 1:* sort all N by (−score, id),
O(N log N). *Rung 2:* `np.partition` finds the k-th value in O(N); sort only the c ≥ k
candidates at or above it, O(N + c log c). *Rung 3:* one matmul for all queries. *Rung 4*
(repo): stream chunks through a k-heap, O(N log k), O(k + chunk) memory. Then ANN (→ §40.7).

```python
import numpy as np

def l2_normalize(X):
    X = np.asarray(X, dtype=np.float64)
    n = np.linalg.norm(X, axis=-1, keepdims=True)
    return np.divide(X, n, out=np.zeros_like(X), where=n > 0)   # zero row -> 0

def topk(scores, k):                     # best first; equal scores -> smaller id first
    n, k = len(scores), min(k, len(scores))
    if k <= 0:
        return []
    kth = np.partition(scores, n - k)[n - k]             # k-th largest value, O(N)
    cand = np.flatnonzero(scores >= kth)                 # k items, more if tied at kth
    order = cand[np.lexsort((cand, -scores[cand]))][:k]  # sort only the candidates
    return [(int(i), round(float(scores[i]), 3)) for i in order]

def search(Q, D, k):                     # cosine top-k for every query, one matmul
    S = l2_normalize(np.atleast_2d(Q)) @ l2_normalize(D).T
    return [topk(row, k) for row in S]

D = np.array([[1.0, 1.0], [5.0, 0.5], [0.1, 0.1], [0.0, 0.0], [2.0, 2.0]])
q = np.array([1.0, 1.0])
print("dot   :", np.argsort(-(D @ q), kind="stable").tolist())
print("cosine:", search(q, D, 9)[0])
s = np.array([0.6, 0.9, 0.8, 0.2, 0.3, 0.9, 0.0, 0.8])
print(topk(s, 3), np.argpartition(-s, 2)[:3].tolist())
```

```text
dot   : [1, 4, 0, 2, 3]
cosine: [(0, 1.0), (2, 1.0), (4, 1.0), (1, 0.774), (3, 0.0)]
[(1, 0.9), (5, 0.9), (2, 0.8)] [1, 5, 7]
```

**Wrong but tempting:** `np.argpartition` alone (unsorted,
arbitrary tie member: id 7, not 2); `np.argsort(s)[::-1]` (ties in no guaranteed order; with
`kind="stable"` the larger id always wins); exact score equality across code paths (streamed
and batched scores *can* differ in the last bit). **Edge cases:** k = 0, k > N, zero vectors,
duplicates, NaN (raise). **Follow-ups:** filter before or after ranking (→ §40.4)? Evaluating
an ANN index? Recall@K against this exact search.
→ repo: `chapters/ch38_tokenization_embeddings/solutions/ex08_topk_similarity_search.py`

## 38.7 Embedding layer implementation

**Worked problem 4.** Rung 1: one-hot ids times the V × D table, O(n·V·D). Rung 2 *gathers*,
`W[ids]`, O(n·D); the backward *scatter-adds*: row v sums the
gradients at its positions.

```python
import numpy as np

class Embedding:
    def __init__(self, V, D, padding_idx=None, seed=0):
        self.W = np.random.default_rng(seed).standard_normal((V, D))
        self.pad = padding_idx
        if padding_idx is not None:
            self.W[padding_idx] = 0.0

    def forward(self, ids):                    # (B, T) ints -> (B, T, D); validate range
        return self.W[ids]                     # gather: O(B·T·D)

    def backward(self, ids, grad_out):         # dL/dW, shape (V, D)
        dW = np.zeros_like(self.W)
        np.add.at(dW, np.ravel(ids), grad_out.reshape(-1, self.W.shape[1]))  # scatter-ADD
        if self.pad is not None:
            dW[self.pad] = 0.0                 # padding row never learns
        return dW

emb = Embedding(6, 3, padding_idx=0, seed=38)
ids = np.array([[3, 1, 3, 0]])                 # id 3 twice, 0 = <pad>
G = np.ones((1, 4, 3))                         # upstream gradient
print(emb.backward(ids, G)[[0, 1, 3]].tolist())
wrong = np.zeros((6, 3)); wrong[ids.ravel()] += G.reshape(-1, 3)
print(wrong[3].tolist())                       # buffered +=: one write per index
print(emb.forward(np.array([-1])).shape)       # silently the LAST row: check ids
```

```text
[[0.0, 0.0, 0.0], [1.0, 1.0, 1.0], [2.0, 2.0, 2.0]]
[1.0, 1.0, 1.0]
(1, 3)
```

Row 3 must get 2; `dW[ids] += g` keeps one write. Repo: one-hot check, id checks, finite
differences, masked mean pooling. **Edge cases:** repeated
ids, padding, −1 or V, float ids, empty batch. V = 50,000, D = 768 is 153.6 MB in float32.
**Follow-ups:** why can momentum or weight decay move rows that plain SGD
leaves alone? What do tied embeddings save (→ §39.6)? PyTorch: → §37.3.
→ repo: `chapters/ch38_tokenization_embeddings/solutions/ex09_embedding_layer.py`

## Interviewer's view

- **State invariants and tie rules:** decode(encode(s)) == s; reproducible merges; (−score, id).
- **Guard edges:** zero vectors, k > N, budget 0, repeated ids, padding.
- **Separate costs:** training O(M·U) once; encoding O(n²) per cached piece.
- **Reserve output tokens first**, then pack the prompt.

## Exercises

| ID | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | Char and word tokenizers | ★ | vocabulary |
| ex02 | Train byte-level BPE | ★ | greedy pair merging |
| ex03 | BPE encode/decode, streaming | ★ | rank order |
| ex04 | Token budgets | ★ | truncation |
| ex05 | Hashed embeddings | ★ | feature hashing |
| ex06 | Co-occurrence, PPMI, SVD | ◆ | count-based vectors |
| ex07 | Cosine, dot, normalisation | ★ | similarity |
| ex08 | Top-K similarity search | ★ | partition + ties |
| ex09 | Embedding layer | ★ | gather / scatter-add |
| ex10 | WordPiece, byte fallback | ◆ | longest match |

Index: `chapters/ch38_tokenization_embeddings/README.md`.

## Checkpoint quiz

1. Why can byte-level BPE not emit `[UNK]`?
2. Two pairs tie. What must the trainer do?
3. Why is greedy longest match wrong for BPE?
4. What is wrong with bare `np.argpartition` top-K?
5. Why is `dW[ids] += g` wrong?

<details>
<summary>Answers</summary>

1. Its base is all 256 bytes.
2. A fixed rule (smallest pair).
3. It ignores merge order: unseen sequences.
4. Unsorted; arbitrary boundary tie.
5. A repeated id is written once; `np.add.at` sums.

</details>

## Summary card

- **Granularity:** characters (long T), words (OOV), byte subwords (neither).
- **BPE:** merge the max pair, ties by smallest; encode by lowest rank.
- **WordPiece:** greedy longest match; whole-word `[UNK]` or byte fallback.
- **Budget:** window − reserve; system + newest contiguous turns.
- **Embeddings:** similarity as construction defines it.
- **Search:** normalise once, one matmul, `np.partition` + (−score, id); zero → 0.
- **Layer:** `W[ids]` forward, `np.add.at` backward, padding row frozen.
