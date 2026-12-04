# Chapter 09 — Arrays, Strings and Hashing

Manuscript: `manuscript/ch09_arrays_strings_hashing.md`

Every solution implements each rung of its approach ladder (brute force → improved → optimal), and
every test file cross-checks the rungs against each other on seeded random inputs. Where a
*wrong-but-tempting* answer is worth seeing fail, it is implemented as `wrong_*` (or `naive_*`)
and a test pins down the failure.

| # | File | Title | Tier | Section | Pattern |
|---|---|---|---|---|---|
| 01 | `ex01_move_zeroes.py` | Move zeroes to the end, in place | ★ Core | 9.1 | read/write pointer (→ §10.2) |
| 02 | `ex02_product_except_self.py` | Product of array except self | ★ Core | 9.1 | prefix/suffix passes |
| 03 | `ex03_valid_anagram.py` | Valid anagram | ★ Core | 9.2 | frequency counting |
| 04 | `ex04_top_k_frequent.py` | Top-k frequent elements | ★ Core | 9.2 | Counter + bucket sort (→ §15.4) |
| 05 | `ex05_two_sum.py` | Two sum (unsorted) | ★ Core | 9.3 | hash map complement lookup |
| 06 | `ex06_k_diff_pairs.py` | Count distinct k-difference pairs | ★ Core | 9.3 | two-sum family with `Counter` |
| 07 | `ex07_group_anagrams.py` | Group anagrams | ★ Core | 9.4 | grouping by canonical key |
| 08 | `ex08_valid_palindrome.py` | Valid palindrome; one deletion allowed | ★ Core | 9.5 | two-ended string scan |
| 09 | `ex09_longest_palindromic_substring.py` | Longest palindromic substring | ◆ Extended | 9.5 | expand around centre |
| 10 | `ex10_spiral_matrix.py` | Spiral order and diagonals | ★ Core | 9.6 | shrinking boundaries |
| 11 | `ex11_rotate_matrix.py` | Rotate a square matrix in place | ★ Core | 9.6 | transpose + reverse |
| 12 | `ex12_missing_and_duplicate.py` | First missing positive; missing and duplicate | ◆ Extended | 9.7 | cyclic sort, sign marking |
| 13 | `ex13_longest_consecutive.py` | Longest consecutive run; duplicates | ★ Core | 9.8 | set membership, run starts |
| 14 | `ex14_encode_decode_strings.py` | Encode/decode a list of strings; RLE | ★ Core | 9.9, 9.5 | length-prefix framing |

## How to run

```bash
.venv/Scripts/python chapters/ch09_arrays_strings_hashing/solutions/ex05_two_sum.py
.venv/Scripts/python -m pytest chapters/ch09_arrays_strings_hashing                       # reference solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch09_arrays_strings_hashing      # your stubs
.venv/Scripts/python tools/run_all.py --chapter 09                                        # regenerate outputs/
```

Stubs in `exercises/` keep the same signatures and `main()`; implement the bodies that raise
`NotImplementedError`. The `wrong_*` and `naive_*` functions are left implemented on purpose: run
them to see how they fail.
