# Results  (2026-12-03 19:28)

LLM: **qwen3:4b** · JSON: schema-constrained by Ollama · the rule methods (B0–B4) do not use the LLM, so they are the same in every run.

Input files (test): 37 real attachments (PDF/Word), 83 bulletins written as .md (no readable attachment).

Labels: `experiment/data/labels_oir_total.csv` · cases: 200 · dev 80 / test 120 · seed 13

## Summary in plain words

Every method answered the same **120 test questions**. An answer counts as **correct** when the label matches the answer key and, for UPDATE, it also names the right old bulletin. Percentages are out of all 120 questions. "Right label" ignores which old bulletin was named.

### How often each method was right

| method | ✅ correct | ❌ wrong | right label (ignoring the old bulletin) | correct UPDATE | correct NEW | correct REDUNDANT |
|---|---|---|---|---|---|---|
| B0 majority | **0.0% (0)** | 100.0% (120) | 64.2% (77) | 0.0% (0) | 0.0% (0) | 0.0% (0) |
| B1 metadata/title | **42.5% (51)** | 57.5% (69) | 59.2% (71) | 20.8% (25) | 20.8% (25) | 0.8% (1) |
| B2 cosine (e5) | **47.5% (57)** | 52.5% (63) | 61.7% (74) | 30.0% (36) | 17.5% (21) | 0.0% (0) |
| B3 BM25 | **46.7% (56)** | 53.3% (64) | 68.3% (82) | 30.0% (36) | 15.0% (18) | 1.7% (2) |
| B4 reranker | **39.2% (47)** | 60.8% (73) | 58.3% (70) | 18.3% (22) | 19.2% (23) | 1.7% (2) |
| B5 type gate + BM25 | **55.8% (67)** | 44.2% (53) | 77.5% (93) | 29.2% (35) | 25.0% (30) | 1.7% (2) |
| M1 LLM zero-shot | **29.2% (35)** | 70.8% (85) | 40.8% (49) | 0.0% (0) | 29.2% (35) | 0.0% (0) |
| M2 LLM + candidates | **55.8% (67)** | 44.2% (53) | 64.2% (77) | 35.0% (42) | 20.0% (24) | 0.8% (1) |
| M3 LLM + few-shot | **51.7% (62)** | 48.3% (58) | 66.7% (80) | 32.5% (39) | 18.3% (22) | 0.8% (1) |
| M4 cascade | **55.0% (66)** | 45.0% (54) | 62.5% (75) | 33.3% (40) | 20.0% (24) | 1.7% (2) |
| M5 type gate + LLM | **63.3% (76)** | 36.7% (44) | 71.7% (86) | 35.0% (42) | 27.5% (33) | 0.8% (1) |
| *average of rules (B1–B4)* | *44.0%* | *56.0%* | | | | |
| *average of AI (M1–M4)* | *51.0%* | *49.0%* | | | | |

### Why the wrong answers were wrong

Each column is the share of all questions that went wrong in that way; the last column is the most common mistake as a share of that method's mistakes.

| method | false UPDATE | missed UPDATE | wrong target | other | most common mistake |
|---|---|---|---|---|---|
| B0 majority | 33.3% (40) | 0.0% (0) | 64.2% (77) | 2.5% (3) | wrong target: 64% of its mistakes |
| B1 metadata/title | 12.5% (15) | 26.7% (32) | 16.7% (20) | 1.7% (2) | missed UPDATE: 46% of its mistakes |
| B2 cosine (e5) | 15.8% (19) | 20.0% (24) | 14.2% (17) | 2.5% (3) | missed UPDATE: 38% of its mistakes |
| B3 BM25 | 18.3% (22) | 12.5% (15) | 21.7% (26) | 0.8% (1) | wrong target: 41% of its mistakes |
| B4 reranker | 13.3% (16) | 26.7% (32) | 19.2% (23) | 1.7% (2) | missed UPDATE: 44% of its mistakes |
| B5 type gate + BM25 | 8.3% (10) | 13.3% (16) | 21.7% (26) | 0.8% (1) | wrong target: 49% of its mistakes |
| M1 LLM zero-shot | 3.3% (4) | 52.5% (63) | 11.7% (14) | 3.3% (4) | missed UPDATE: 74% of its mistakes |
| M2 LLM + candidates | 11.7% (14) | 20.8% (25) | 8.3% (10) | 3.3% (4) | missed UPDATE: 47% of its mistakes |
| M3 LLM + few-shot | 14.2% (17) | 16.7% (20) | 15.0% (18) | 2.5% (3) | missed UPDATE: 34% of its mistakes |
| M4 cascade | 11.7% (14) | 23.3% (28) | 7.5% (9) | 2.5% (3) | missed UPDATE: 52% of its mistakes |
| M5 type gate + LLM | 4.2% (5) | 20.8% (25) | 8.3% (10) | 3.3% (4) | missed UPDATE: 57% of its mistakes |

*false UPDATE* = said UPDATE but it is really NEW (fooled by a look-alike) · *missed UPDATE* = it really replaces an old bulletin but the method said NEW/REDUNDANT · *wrong target* = said UPDATE correctly but named the wrong old bulletin · *other* = REDUNDANT confused with NEW or UPDATE.

### Conclusion

- **The bar to beat:** always answering UPDATE (B0 majority) already gets the label right 64.2% (77) of the time, because most test questions are UPDATEs - but it never names which old bulletin, so it is fully correct 0% of the time. A method is only useful if it clearly beats this; macro-F1 is the fairer score because it also rewards getting NEW and REDUNDANT right.
- **Most often right:** M5 type gate + LLM, 63.3% (76) correct.
- **Best on the main score (macro-F1):** B5 type gate + BM25, 0.772.
- **Least often right (not counting B0):** M1 LLM zero-shot, 29.2% (35) correct.
- **Main weakness of B5 type gate + BM25:** wrong target (UPDATE, but wrong old bulletin) - 49% of its mistakes.
- **Main weakness of M5 type gate + LLM:** missed UPDATE (really UPDATE, said NEW/REDUNDANT) - 57% of its mistakes.
- **AI vs rules** - each AI setup is compared with **B4 reranker**, the rule that scored best on the *practice* questions (chosen there so the comparison is not picked after seeing the test). "Significant" means p < 0.05 after correcting for the several comparisons:
  - M1 LLM zero-shot: **not significantly different** in how often it is correct (29.2% (35) vs 39.2% (47), p = 0.073). On macro-F1 the difference is -0.284.
  - M2 LLM + candidates: significantly **more** often correct (55.8% (67) vs 39.2% (47), p = 0.022). On macro-F1 the difference is -0.031.
  - M3 LLM + few-shot: **not significantly different** in how often it is correct (51.7% (62) vs 39.2% (47), p = 0.063). On macro-F1 the difference is -0.007.
  - M4 cascade: significantly **more** often correct (55.0% (66) vs 39.2% (47), p = 0.028). On macro-F1 the difference is -0.013.
  - M5 type gate + LLM: significantly **more** often correct (63.3% (76) vs 39.2% (47), p = 0.000). On macro-F1 the difference is +0.030.

## Class distribution

| split | UPDATE | NEW | REDUNDANT |
|---|---|---|---|
| dev | 52 | 26 | 2 |
| test | 77 | 40 | 3 |

Test cases by sampling pool: random {'UPDATE': 17, 'NEW': 24, 'REDUNDANT': 1}, semantic {'UPDATE': 17, 'NEW': 8}, title {'UPDATE': 43, 'NEW': 8, 'REDUNDANT': 2}

Gold target (UPDATE/REDUNDANT, n=80) in e5 top-1: 0.56, top-5: 0.76, top-10: 0.78 — M2 cannot name a target that is not in its top-5.

## Main table (test split)

| condition | macro-F1 [95% CI] | acc | F1 UPD | F1 NEW | F1 RED | target cond. | target joint | s/decision | tokens/decision | LLM calls |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 majority | 0.261 [0.24, 0.28] | 0.642 | 0.78 | 0.00 | 0.00 | 0.00 | 0.00 | ≈0 | 0 | – |
| B1 metadata/title | 0.488 [0.35, 0.65] | 0.592 | 0.65 | 0.53 | 0.29 | 0.56 | 0.32 | ≈0 | 0 | – |
| B2 cosine (e5) | 0.397 [0.33, 0.46] | 0.617 | 0.70 | 0.49 | 0.00 | 0.68 | 0.47 | ≈0 | 0 | – |
| B3 BM25 | 0.686 [0.39, 0.80] | 0.683 | 0.77 | 0.49 | 0.80 | 0.58 | 0.47 | ≈0 | 0 | – |
| B4 reranker | 0.547 [0.35, 0.69] | 0.583 | 0.65 | 0.49 | 0.50 | 0.49 | 0.29 | ≈0 | 0 | – |
| B5 type gate + BM25 | 0.772 [0.48, 0.88] | 0.775 | 0.82 | 0.70 | 0.80 | 0.57 | 0.45 | ≈0 | 0 | – |
| M1 LLM zero-shot | 0.264 [0.21, 0.32] | 0.408 | 0.29 | 0.50 | 0.00 | 0.00 | 0.00 | 8.19 | 1073 | 120/120 |
| M2 LLM + candidates | 0.516 [0.38, 0.67] | 0.642 | 0.72 | 0.55 | 0.29 | 0.81 | 0.55 | 26.27 | 2998 | 117/120 |
| M3 LLM + few-shot | 0.541 [0.38, 0.71] | 0.667 | 0.75 | 0.54 | 0.33 | 0.68 | 0.51 | 25.83 | 8330 | 120/120 |
| M4 cascade | 0.535 [0.39, 0.67] | 0.625 | 0.70 | 0.55 | 0.36 | 0.82 | 0.52 | 25.54 | 2920 | 113/120 |
| M5 type gate + LLM | 0.577 [0.44, 0.73] | 0.717 | 0.76 | 0.68 | 0.29 | 0.81 | 0.55 | 23.54 | 2710 | 103/120 |

*s/decision and tokens/decision are averaged over all test cases, so the cascade's cost includes the cases it settled without the LLM. Latency is wall-clock on the local GPU and includes model load for the first call.*

## LLM reliability and speed (qwen3:4b)

| condition | LLM calls | valid JSON | recovered JSON | invalid JSON | request failed | mean s | median s | slowest 10% s |
|---|---|---|---|---|---|---|---|---|
| M1 LLM zero-shot | 120 | 100.0% (120) | 0.0% (0) | 0.0% (0) | 0.0% (0) | 8.19 | 7.37 | 12.69 |
| M2 LLM + candidates | 120 | 97.5% (117) | 0.0% (0) | 0.0% (0) | 2.5% (3) | 26.94 | 25.80 | 37.90 |
| M3 LLM + few-shot | 120 | 100.0% (120) | 0.0% (0) | 0.0% (0) | 0.0% (0) | 25.83 | 23.59 | 38.70 |
| M4 cascade | 116 | 97.4% (113) | 0.0% (0) | 0.0% (0) | 2.6% (3) | 27.12 | 25.82 | 38.20 |
| M5 type gate + LLM | 120 | 85.8% (103) | 0.0% (0) | 0.0% (0) | 0.8% (1) | 27.42 | 26.24 | 39.12 |

*recovered* = valid only after cutting text around the JSON object (e.g. ```json fences). With schema-constrained JSON (the default) invalid JSON is practically impossible; run with `--free-json` to measure whether the model produces valid JSON by itself.

## Significance vs best baseline (B4 reranker, chosen on dev)

Correct = right label, and for UPDATE also the right target. Exact McNemar, Holm-adjusted across the comparisons. The macro-F1 difference uses a paired bootstrap.

| condition | only baseline right | only condition right | McNemar p | Holm p | ΔmacroF1 [95% CI] |
|---|---|---|---|---|---|
| M1 LLM zero-shot | 25 | 13 | 0.0730 | 0.0730 | -0.284 [-0.45, -0.08] |
| M2 LLM + candidates | 14 | 34 | 0.0055 | 0.0221 | -0.031 [-0.21, +0.14] |
| M3 LLM + few-shot | 14 | 29 | 0.0315 | 0.0631 | -0.007 [-0.20, +0.17] |
| M4 cascade | 15 | 34 | 0.0094 | 0.0282 | -0.013 [-0.22, +0.21] |
| M5 type gate + LLM | 8 | 37 | 0.0000 | 0.0001 | +0.030 [-0.15, +0.20] |

## Tuned parameters (from dev)

- B0 majority: label=UPDATE
- B1 metadata/title: t_title=0.8, t_body=1.01
- B2 cosine (e5): t_upd=0.9163, t_red=9000000000.0
- B3 BM25: t_upd=0.2929, t_red=1.0
- B4 reranker: t_upd=0.9767, t_red=0.9989
- M4 cascade: t_new=None

## Macro-F1 by input file type (test)

| condition | attachment (PDF/Word) | bulletin-md |
|---|---|---|
| B0 majority | 0.31 (n=37) | 0.23 (n=83) |
| B1 metadata/title | 0.27 (n=37) | 0.54 (n=83) |
| B2 cosine (e5) | 0.28 (n=37) | 0.45 (n=83) |
| B3 BM25 | 0.36 (n=37) | 0.71 (n=83) |
| B4 reranker | 0.23 (n=37) | 0.65 (n=83) |
| B5 type gate + BM25 | 0.36 (n=37) | 0.82 (n=83) |
| M1 LLM zero-shot | 0.16 (n=37) | 0.30 (n=83) |
| M2 LLM + candidates | 0.34 (n=37) | 0.56 (n=83) |
| M3 LLM + few-shot | 0.30 (n=37) | 0.59 (n=83) |
| M4 cascade | 0.34 (n=37) | 0.57 (n=83) |
| M5 type gate + LLM | 0.37 (n=37) | 0.63 (n=83) |

## Macro-F1 by sampling pool (test)

| condition | random | semantic | title |
|---|---|---|---|
| B0 majority | 0.19 (n=42) | 0.27 (n=25) | 0.30 (n=53) |
| B1 metadata/title | 0.79 (n=42) | 0.26 (n=25) | 0.24 (n=53) |
| B2 cosine (e5) | 0.42 (n=42) | 0.23 (n=25) | 0.32 (n=53) |
| B3 BM25 | 0.77 (n=42) | 0.26 (n=25) | 0.54 (n=53) |
| B4 reranker | 0.41 (n=42) | 0.30 (n=25) | 0.59 (n=53) |
| B5 type gate + BM25 | 0.81 (n=42) | 0.47 (n=25) | 0.71 (n=53) |
| M1 LLM zero-shot | 0.30 (n=42) | 0.27 (n=25) | 0.19 (n=53) |
| M2 LLM + candidates | 0.40 (n=42) | 0.31 (n=25) | 0.59 (n=53) |
| M3 LLM + few-shot | 0.45 (n=42) | 0.37 (n=25) | 0.49 (n=53) |
| M4 cascade | 0.63 (n=42) | 0.31 (n=25) | 0.47 (n=53) |
| M5 type gate + LLM | 0.48 (n=42) | 0.44 (n=25) | 0.64 (n=53) |

## Confusion matrices (rows = gold, cols = predicted: UPD / NEW / RED)

**B0 majority**
```
UPD    77    0    0
NEW    40    0    0
RED     3    0    0
```
**B1 metadata/title**
```
UPD    45   29    3
NEW    15   25    0
RED     2    0    1
```
**B2 cosine (e5)**
```
UPD    53   24    0
NEW    19   21    0
RED     3    0    0
```
**B3 BM25**
```
UPD    62   15    0
NEW    22   18    0
RED     1    0    2
```
**B4 reranker**
```
UPD    45   30    2
NEW    16   23    1
RED     1    0    2
```
**B5 type gate + BM25**
```
UPD    61   16    0
NEW    10   30    0
RED     1    0    2
```
**M1 LLM zero-shot**
```
UPD    14   63    0
NEW     4   35    1
RED     0    3    0
```
**M2 LLM + candidates**
```
UPD    52   24    1
NEW    14   24    2
RED     2    0    1
```
**M3 LLM + few-shot**
```
UPD    57   19    1
NEW    17   22    1
RED     2    0    1
```
**M4 cascade**
```
UPD    49   24    4
NEW    14   24    2
RED     1    0    2
```
**M5 type gate + LLM**
```
UPD    52   24    1
NEW     5   33    2
RED     2    0    1
```

## H1 error counts (test)

| condition | false-UPDATE (gold NEW) | missed-UPDATE | wrong target | of which flagged template_trap / reworded |
|---|---|---|---|---|
| B0 majority | 40 | 0 | 77 | 4 / 0 |
| B1 metadata/title | 15 | 32 | 20 | 3 / 14 |
| B2 cosine (e5) | 19 | 24 | 17 | 1 / 7 |
| B3 BM25 | 22 | 15 | 26 | 3 / 5 |
| B4 reranker | 16 | 32 | 23 | 2 / 14 |
| B5 type gate + BM25 | 10 | 16 | 26 | 1 / 6 |
| M1 LLM zero-shot | 4 | 63 | 14 | 1 / 20 |
| M2 LLM + candidates | 14 | 25 | 10 | 2 / 9 |
| M3 LLM + few-shot | 17 | 20 | 18 | 2 / 6 |
| M4 cascade | 14 | 28 | 9 | 2 / 9 |
| M5 type gate + LLM | 5 | 25 | 10 | 0 / 9 |