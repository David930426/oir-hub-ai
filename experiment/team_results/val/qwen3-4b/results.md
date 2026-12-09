# Results  (2026-12-08 23:17)

LLM: **qwen3:4b** · JSON: schema-constrained by Ollama · the rule methods (B0–B4) do not use the LLM, so they are the same in every run.

Input files (test): 37 real attachments (PDF/Word), 83 bulletins written as .md (no readable attachment).

Labels: `experiment/data/labels_oir_total.csv` · cases: 200 · dev 80 / test 120 · seed 13

## Summary in plain words

Every method answered the same **120 test questions**. An answer counts as **correct** when the label matches the answer key and, for UPDATE, it also names the right old bulletin. Percentages are out of all 120 questions. "Right label" ignores which old bulletin was named.

### How often each method was right

| method | ✅ correct | ❌ wrong | right label (ignoring the old bulletin) | correct UPDATE | correct NEW | correct REDUNDANT |
|---|---|---|---|---|---|---|
| B0 majority | **0.0% (0)** | 100.0% (120) | 64.2% (77) | 0.0% (0) | 0.0% (0) | 0.0% (0) |
| B1 metadata/title | **45.0% (54)** | 55.0% (66) | 65.0% (78) | 27.5% (33) | 16.7% (20) | 0.8% (1) |
| B2 cosine (e5) | **52.5% (63)** | 47.5% (57) | 62.5% (75) | 35.8% (43) | 16.7% (20) | 0.0% (0) |
| B3 BM25 | **52.5% (63)** | 47.5% (57) | 70.8% (85) | 37.5% (45) | 15.0% (18) | 0.0% (0) |
| B4 reranker | **44.2% (53)** | 55.8% (67) | 67.5% (81) | 32.5% (39) | 10.0% (12) | 1.7% (2) |
| B5 type gate + BM25 | **62.5% (75)** | 37.5% (45) | 80.8% (97) | 36.7% (44) | 25.8% (31) | 0.0% (0) |
| M1 LLM zero-shot | **30.0% (36)** | 70.0% (84) | 40.8% (49) | 0.0% (0) | 30.0% (36) | 0.0% (0) |
| M2 LLM + candidates | **63.3% (76)** | 36.7% (44) | 68.3% (82) | 42.5% (51) | 20.0% (24) | 0.8% (1) |
| M3 LLM + few-shot | **57.5% (69)** | 42.5% (51) | 70.8% (85) | 38.3% (46) | 18.3% (22) | 0.8% (1) |
| M4 cascade | **61.7% (74)** | 38.3% (46) | 66.7% (80) | 40.0% (48) | 20.0% (24) | 1.7% (2) |
| M5 type gate + LLM | **70.8% (85)** | 29.2% (35) | 75.8% (91) | 41.7% (50) | 28.3% (34) | 0.8% (1) |
| *average of rules (B1–B4)* | *48.5%* | *51.5%* | | | | |
| *average of AI (M1–M4)* | *56.7%* | *43.3%* | | | | |

### Why the wrong answers were wrong

Each column is the share of all questions that went wrong in that way; the last column is the most common mistake as a share of that method's mistakes.

| method | false UPDATE | missed UPDATE | wrong target | other | most common mistake |
|---|---|---|---|---|---|
| B0 majority | 33.3% (40) | 0.0% (0) | 64.2% (77) | 2.5% (3) | wrong target: 64% of its mistakes |
| B1 metadata/title | 16.7% (20) | 16.7% (20) | 20.0% (24) | 1.7% (2) | wrong target: 36% of its mistakes |
| B2 cosine (e5) | 16.7% (20) | 18.3% (22) | 10.0% (12) | 2.5% (3) | missed UPDATE: 39% of its mistakes |
| B3 BM25 | 18.3% (22) | 8.3% (10) | 18.3% (22) | 2.5% (3) | false UPDATE: 39% of its mistakes |
| B4 reranker | 20.8% (25) | 8.3% (10) | 23.3% (28) | 3.3% (4) | wrong target: 42% of its mistakes |
| B5 type gate + BM25 | 7.5% (9) | 9.2% (11) | 18.3% (22) | 2.5% (3) | wrong target: 49% of its mistakes |
| M1 LLM zero-shot | 2.5% (3) | 53.3% (64) | 10.8% (13) | 3.3% (4) | missed UPDATE: 76% of its mistakes |
| M2 LLM + candidates | 11.7% (14) | 16.7% (20) | 5.0% (6) | 3.3% (4) | missed UPDATE: 45% of its mistakes |
| M3 LLM + few-shot | 14.2% (17) | 12.5% (15) | 13.3% (16) | 2.5% (3) | false UPDATE: 33% of its mistakes |
| M4 cascade | 11.7% (14) | 19.2% (23) | 5.0% (6) | 2.5% (3) | missed UPDATE: 50% of its mistakes |
| M5 type gate + LLM | 3.3% (4) | 17.5% (21) | 5.0% (6) | 3.3% (4) | missed UPDATE: 60% of its mistakes |

*false UPDATE* = said UPDATE but it is really NEW (fooled by a look-alike) · *missed UPDATE* = it really replaces an old bulletin but the method said NEW/REDUNDANT · *wrong target* = said UPDATE correctly but named the wrong old bulletin · *other* = REDUNDANT confused with NEW or UPDATE.

### Conclusion

- **The bar to beat:** always answering UPDATE (B0 majority) already gets the label right 64.2% (77) of the time, because most test questions are UPDATEs - but it never names which old bulletin, so it is fully correct 0% of the time. A method is only useful if it clearly beats this; macro-F1 is the fairer score because it also rewards getting NEW and REDUNDANT right.
- **Most often right:** M5 type gate + LLM, 70.8% (85) correct.
- **Best on the main score (macro-F1):** M5 type gate + LLM, 0.605. Same method as above.
- **Least often right (not counting B0):** M1 LLM zero-shot, 30.0% (36) correct.
- **Main weakness of M5 type gate + LLM:** missed UPDATE (really UPDATE, said NEW/REDUNDANT) - 60% of its mistakes.
- **AI vs rules** - each AI setup is compared with **B5 type gate + BM25**, the rule that scored best on the *practice* questions (chosen there so the comparison is not picked after seeing the test). "Significant" means p < 0.05 after correcting for the several comparisons:
  - M1 LLM zero-shot: significantly **less** often correct (30.0% (36) vs 62.5% (75), p = 0.000). On macro-F1 the difference is -0.275.
  - M2 LLM + candidates: **not significantly different** in how often it is correct (63.3% (76) vs 62.5% (75), p = 1.000). On macro-F1 the difference is +0.005.
  - M3 LLM + few-shot: **not significantly different** in how often it is correct (57.5% (69) vs 62.5% (75), p = 1.000). On macro-F1 the difference is +0.030.
  - M4 cascade: **not significantly different** in how often it is correct (61.7% (74) vs 62.5% (75), p = 1.000). On macro-F1 the difference is +0.034.
  - M5 type gate + LLM: **not significantly different** in how often it is correct (70.8% (85) vs 62.5% (75), p = 0.302). On macro-F1 the difference is +0.069.

## Class distribution

| split | UPDATE | NEW | REDUNDANT |
|---|---|---|---|
| dev | 52 | 26 | 2 |
| test | 77 | 40 | 3 |

Test cases by sampling pool: random {'UPDATE': 17, 'NEW': 24, 'REDUNDANT': 1}, semantic {'UPDATE': 17, 'NEW': 8}, title {'UPDATE': 43, 'NEW': 8, 'REDUNDANT': 2}

Gold target (UPDATE/REDUNDANT, n=80) in e5 top-1: 0.69, top-5: 0.88, top-10: 0.89 — M2 cannot name a target that is not in its top-5.

## Main table (test split)

| condition | macro-F1 [95% CI] | acc | F1 UPD | F1 NEW | F1 RED | target cond. | target joint | s/decision | tokens/decision | LLM calls |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 majority | 0.261 [0.24, 0.28] | 0.642 | 0.78 | 0.00 | 0.00 | 0.00 | 0.00 | ≈0 | 0 | – |
| B1 metadata/title | 0.526 [0.37, 0.69] | 0.650 | 0.73 | 0.51 | 0.33 | 0.58 | 0.43 | ≈0 | 0 | – |
| B2 cosine (e5) | 0.399 [0.34, 0.46] | 0.625 | 0.71 | 0.49 | 0.00 | 0.78 | 0.56 | ≈0 | 0 | – |
| B3 BM25 | 0.441 [0.38, 0.50] | 0.708 | 0.79 | 0.53 | 0.00 | 0.67 | 0.58 | ≈0 | 0 | – |
| B4 reranker | 0.520 [0.37, 0.66] | 0.675 | 0.79 | 0.41 | 0.36 | 0.58 | 0.51 | ≈0 | 0 | – |
| B5 type gate + BM25 | 0.536 [0.48, 0.58] | 0.808 | 0.85 | 0.76 | 0.00 | 0.67 | 0.57 | ≈0 | 0 | – |
| M1 LLM zero-shot | 0.261 [0.20, 0.32] | 0.408 | 0.28 | 0.50 | 0.00 | 0.00 | 0.00 | 8.18 | 1117 | 120/120 |
| M2 LLM + candidates | 0.541 [0.40, 0.70] | 0.683 | 0.76 | 0.58 | 0.29 | 0.89 | 0.66 | 26.65 | 3106 | 119/120 |
| M3 LLM + few-shot | 0.566 [0.41, 0.73] | 0.708 | 0.78 | 0.58 | 0.33 | 0.74 | 0.60 | 26.31 | 8377 | 120/120 |
| M4 cascade | 0.570 [0.41, 0.71] | 0.667 | 0.74 | 0.57 | 0.40 | 0.89 | 0.62 | 25.80 | 3013 | 114/120 |
| M5 type gate + LLM | 0.605 [0.47, 0.76] | 0.758 | 0.81 | 0.72 | 0.29 | 0.89 | 0.65 | 23.46 | 2750 | 103/120 |

*s/decision and tokens/decision are averaged over all test cases, so the cascade's cost includes the cases it settled without the LLM. Latency is wall-clock on the local GPU and includes model load for the first call.*

## LLM reliability and speed (qwen3:4b)

| condition | LLM calls | valid JSON | recovered JSON | invalid JSON | request failed | mean s | median s | slowest 10% s |
|---|---|---|---|---|---|---|---|---|
| M1 LLM zero-shot | 120 | 100.0% (120) | 0.0% (0) | 0.0% (0) | 0.0% (0) | 8.18 | 7.36 | 12.76 |
| M2 LLM + candidates | 120 | 99.2% (119) | 0.0% (0) | 0.0% (0) | 0.8% (1) | 26.87 | 25.80 | 37.75 |
| M3 LLM + few-shot | 120 | 100.0% (120) | 0.0% (0) | 0.0% (0) | 0.0% (0) | 26.31 | 24.21 | 38.05 |
| M4 cascade | 115 | 99.1% (114) | 0.0% (0) | 0.0% (0) | 0.9% (1) | 27.16 | 26.03 | 38.12 |
| M5 type gate + LLM | 120 | 85.8% (103) | 0.0% (0) | 0.0% (0) | 0.8% (1) | 27.33 | 26.20 | 38.56 |

*recovered* = valid only after cutting text around the JSON object (e.g. ```json fences). With schema-constrained JSON (the default) invalid JSON is practically impossible; run with `--free-json` to measure whether the model produces valid JSON by itself.

## Significance vs best baseline (B5 type gate + BM25, chosen on dev)

Correct = right label, and for UPDATE also the right target. Exact McNemar, Holm-adjusted across the comparisons. The macro-F1 difference uses a paired bootstrap.

| condition | only baseline right | only condition right | McNemar p | Holm p | ΔmacroF1 [95% CI] |
|---|---|---|---|---|---|
| M1 LLM zero-shot | 48 | 9 | 0.0000 | 0.0000 | -0.275 [-0.35, -0.20] |
| M2 LLM + candidates | 18 | 19 | 1.0000 | 1.0000 | +0.005 [-0.15, +0.17] |
| M3 LLM + few-shot | 22 | 16 | 0.4177 | 1.0000 | +0.030 [-0.14, +0.21] |
| M4 cascade | 20 | 19 | 1.0000 | 1.0000 | +0.034 [-0.14, +0.18] |
| M5 type gate + LLM | 8 | 18 | 0.0755 | 0.3021 | +0.069 [-0.07, +0.23] |

## Tuned parameters (from dev)

- B0 majority: label=UPDATE
- B1 metadata/title: t_title=0.7, t_body=1.01
- B2 cosine (e5): t_upd=0.9174, t_red=0.968
- B3 BM25: t_upd=0.2957, t_red=9000000000.0
- B4 reranker: t_upd=0.8884, t_red=0.9987
- M4 cascade: t_new=0.8370368490682373

## Macro-F1 by input file type (test)

| condition | attachment (PDF/Word) | bulletin-md |
|---|---|---|
| B0 majority | 0.31 (n=37) | 0.23 (n=83) |
| B1 metadata/title | 0.33 (n=37) | 0.56 (n=83) |
| B2 cosine (e5) | 0.27 (n=37) | 0.46 (n=83) |
| B3 BM25 | 0.45 (n=37) | 0.43 (n=83) |
| B4 reranker | 0.27 (n=37) | 0.61 (n=83) |
| B5 type gate + BM25 | 0.45 (n=37) | 0.55 (n=83) |
| M1 LLM zero-shot | 0.13 (n=37) | 0.31 (n=83) |
| M2 LLM + candidates | 0.38 (n=37) | 0.57 (n=83) |
| M3 LLM + few-shot | 0.35 (n=37) | 0.59 (n=83) |
| M4 cascade | 0.36 (n=37) | 0.60 (n=83) |
| M5 type gate + LLM | 0.38 (n=37) | 0.65 (n=83) |

## Macro-F1 by sampling pool (test)

| condition | random | semantic | title |
|---|---|---|---|
| B0 majority | 0.19 (n=42) | 0.27 (n=25) | 0.30 (n=53) |
| B1 metadata/title | 0.82 (n=42) | 0.28 (n=25) | 0.27 (n=53) |
| B2 cosine (e5) | 0.42 (n=42) | 0.23 (n=25) | 0.33 (n=53) |
| B3 BM25 | 0.46 (n=42) | 0.26 (n=25) | 0.34 (n=53) |
| B4 reranker | 0.41 (n=42) | 0.34 (n=25) | 0.55 (n=53) |
| B5 type gate + BM25 | 0.52 (n=42) | 0.47 (n=25) | 0.52 (n=53) |
| M1 LLM zero-shot | 0.30 (n=42) | 0.27 (n=25) | 0.19 (n=53) |
| M2 LLM + candidates | 0.50 (n=42) | 0.31 (n=25) | 0.59 (n=53) |
| M3 LLM + few-shot | 0.49 (n=42) | 0.37 (n=25) | 0.55 (n=53) |
| M4 cascade | 0.71 (n=42) | 0.31 (n=25) | 0.50 (n=53) |
| M5 type gate + LLM | 0.56 (n=42) | 0.44 (n=25) | 0.67 (n=53) |

## Confusion matrices (rows = gold, cols = predicted: UPD / NEW / RED)

**B0 majority**
```
UPD    77    0    0
NEW    40    0    0
RED     3    0    0
```
**B1 metadata/title**
```
UPD    57   18    2
NEW    20   20    0
RED     2    0    1
```
**B2 cosine (e5)**
```
UPD    55   22    0
NEW    20   20    0
RED     3    0    0
```
**B3 BM25**
```
UPD    67   10    0
NEW    22   18    0
RED     3    0    0
```
**B4 reranker**
```
UPD    67    7    3
NEW    25   12    3
RED     1    0    2
```
**B5 type gate + BM25**
```
UPD    66   11    0
NEW     9   31    0
RED     3    0    0
```
**M1 LLM zero-shot**
```
UPD    13   64    0
NEW     3   36    1
RED     0    3    0
```
**M2 LLM + candidates**
```
UPD    57   19    1
NEW    14   24    2
RED     2    0    1
```
**M3 LLM + few-shot**
```
UPD    62   14    1
NEW    17   22    1
RED     2    0    1
```
**M4 cascade**
```
UPD    54   20    3
NEW    14   24    2
RED     1    0    2
```
**M5 type gate + LLM**
```
UPD    56   20    1
NEW     4   34    2
RED     2    0    1
```

## H1 error counts (test)

| condition | false-UPDATE (gold NEW) | missed-UPDATE | wrong target | of which flagged template_trap / reworded |
|---|---|---|---|---|
| B0 majority | 40 | 0 | 77 | 4 / 0 |
| B1 metadata/title | 20 | 20 | 24 | 3 / 10 |
| B2 cosine (e5) | 20 | 22 | 12 | 1 / 6 |
| B3 BM25 | 22 | 10 | 22 | 3 / 4 |
| B4 reranker | 25 | 10 | 28 | 4 / 4 |
| B5 type gate + BM25 | 9 | 11 | 22 | 1 / 5 |
| M1 LLM zero-shot | 3 | 64 | 13 | 1 / 20 |
| M2 LLM + candidates | 14 | 20 | 6 | 2 / 7 |
| M3 LLM + few-shot | 17 | 15 | 16 | 2 / 5 |
| M4 cascade | 14 | 23 | 6 | 2 / 7 |
| M5 type gate + LLM | 4 | 21 | 6 | 0 / 8 |