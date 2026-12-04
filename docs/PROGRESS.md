# Build progress (orchestrator log)

Status per chapter: `todo` → `writing` → `review` → `fixing` → `PASS (score)`.
Agent names: writer `wNN`, reviewer `rNN` (re-review by messaging the same reviewer).
Concurrency cap: ~6 agents (hit the 5-hour usage limit at ~11; again at 8 in session 3 — resume stopped agents via SendMessage).

| Ch | Status | Notes |
|---|---|---|
| 02 | PASS 9.85 | r02 v1 9.0 → v2 9.85 |
| 03 | PASS 9.7 | v1 9.0 → v2 9.7; ch48 tie rule fixed by orchestrator |
| 04 | PASS 9.9 | |
| 06 | PASS 9.85 | 12.0 pages |
| 08 | PASS 9.75 | v1 9.3 → v2 9.75 |
| 10 | PASS 9.6 | 11.0 pages |
| 12 | PASS 9.8 | + to_rpn malformed-input fix |
| 13 | PASS 9.7 | final polish |
| 14 | PASS 9.75 | v1 8.35 (TODO outputs, recursion limits) → v2 9.75 |
| 15 | PASS 9.8 | v1 9.0 (2 tech errors) → v2 9.8 |
| 17 | PASS 9.8 | v1 9.0 (complexity claim) → v2 9.8 |
| 19 | PASS 9.8 | v1 9.4 → v2 9.8 (+2 small fixes by orchestrator) |
| 21 | PASS 9.9 | v1 9.0 (RK bound, period def, Fermat) → v2 9.9 |
| 22 | PASS 9.85 | v1 9.0 → v2 9.3 (flaky ex06) → v3 9.85 |
| 24 | PASS 9.8 | v1 9.0 → v2 9.8 (last IntEnum sentence fixed by orchestrator) |
| 25 | PASS 9.9 | v1 9.0 (class-decorator claim) → v2 9.9 |
| 27 | PASS 9.9 | v1 9.0 → v2 9.9 (+ lock assert tightened by orchestrator) |
| 28 | PASS 9.8 | v1 9.0 → v2 9.8 (+2 table/wording fixes by orchestrator) |
| 30 | PASS 9.8 | v1 9.0 → v2 9.8 (+ SUM-trap row by orchestrator) |
| 32 | PASS 9.7 | v1 8.65 → v2 9.7 (+4 final fixes) |
| 34 | PASS 9.8 | v1 9.0 → v2 9.0 (alias scope) → v3 9.8 |
| 35 | PASS 9.85 | v1 9.4 → v2 9.85 (+2 wording fixes by orchestrator) |
| 37 | PASS 9.6 | v1 9.0 → v2 9.6 |
| 39 | PASS 9.6 | v1 8.8 → v2 9.6 (mask-order line fixed by orchestrator) |
| 40 | PASS 9.8 | v1 9.0 → v2 9.8 |
| 43 | PASS 9.9 | v1 9.0 → v2 9.9 (+ objective split by orchestrator) |
| 44 | PASS 9.85 | v1 9.0 → v2 9.85 |
| 46 | PASS 9.9 | v1 9.0 → v2 9.9 |
| 47 | review | r47 (note: Ch45 refs limited to #049–056 until bank exists) |
| 01 | review | r01 |
| 05 | review? | check_book ok; confirm score |
| 07 | PASS 10.0 | r07 v1 9.0 (reverse=True tie-order claim) → v2 10.0 (14.1→12.0 pp) |
| 09 | PASS 9.6 | r09 v1 9.0 (§9.7 Floyd) → v2 9.6 after summary-card Floyd line fixed by orchestrator |
| 11 | PASS 9.75 | r11 v1 9.0 (smaller-side recursion claim) → v2 9.75 (+edge-case line restored by orchestrator) |
| 16 | PASS 9.7 | r16 v1 9.7; minor fixes applied by w16 (full repo paths, halving note, begin==end guard + test) |
| 18 | PASS 9.9 | r18 v1 9.0 (subset memory claim) → v2 9.9 (+2 optional wording fixes by orchestrator) |
| 20 | PASS 9.8 | r20 v1 9.0 (Jump Game II claim) → v2 9.8 (+objectives bullet & two-pass recognise row restored by orchestrator) |
| 23 | PASS 9.9 | r23 v1 9.9 (+why-move-up & objective wording by orchestrator) |
| 26 | PASS 9.8 | r26 v1 9.0 (naive==aware; business-day steps) → v2 9.8 |
| 29 | PASS 9.9 | r29 v1 9.45 (structure: LFU trace, edge cases, repo paths) → v2 9.9 |
| 31 | PASS 9.75 | r31 v1 8.85 (mixed-version traceback; ex05 float drift; timing footer) → v2 9.75 |
| 33 | PASS 9.8 | r33 v1 9.0 (std overgeneralised; vectorize drawdown rung) → v2 9.8 (+Gram residue wording by orchestrator) |
| 36 | PASS 9.7 | r36 v1 9.0 (Gaussian NB NaN; κ wording) → v2 9.7 capped (singular-column claim) → fixed per r36 spec, verified by orchestrator |
| 38 | PASS 9.65 | r38 v1 9.0 (crc32 units; argsort ties; BLAS print) → v2 9.65 (+portable cos>1 demo & rewrap by orchestrator) |
| 41 | PASS 9.9 | r41 v1 9.0 (sleep=None crash; ReAct drops Thought) → v2 9.9 (+§41.5 why-move-up by orchestrator) |
| 42 | fixing | r42 v1 9.0 (timeout-tie mechanism wrong; probe-slot leak in listing; 9.25 raw) → w42 fixing |
| 48 | PASS 9.7 | r48 v1 9.7 (+mock day, sleep advice, rating scale, ex01 ◆ applied by w48) |

Queue (new chapters): (none)
ch45 bank (brief: scratchpad/ch45_bank_brief.md): A 001–024 DONE (211 tests) · B 025–048 DONE (ex033, ex028 replaced after dup check) · C 049–078 DONE (229 tests; interview_version→minimal; ex065 replaced → max_of_window_minimums) · D 079–098 DONE (146 tests) · E 099–120 DONE (200 tests; ex119 runtime checked) · F 121–150 writing · G lab01–30 writing · then ch45 README + manuscript
Queue (complete existing chapters + manuscript): (none)
Last: front matter + appendices A–H, full-book check, BOOK.md build.

Recurring reviewer catches (put in every writer brief): overstated CPython claims; untested timing numbers;
ladder rungs w/o complexity; listings that don't run standalone (missing imports/helpers); wrong § cross-refs;
over budget.

Cross-chapter TODOs:
- (done) ch48 ex02 sorts attempts by date only (stable), matching ch03 ex05.
