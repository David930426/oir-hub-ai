# Results  (2026-12-09 02:17)

LLM: **llama3.2:3b** · JSON: schema-constrained by Ollama · the rule methods (B0–B4) do not use the LLM, so they are the same in every run.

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
| M1 LLM zero-shot | **24.2% (29)** | 75.8% (91) | 50.8% (61) | 0.0% (0) | 24.2% (29) | 0.0% (0) |
| M2 LLM + candidates | **41.7% (50)** | 58.3% (70) | 60.0% (72) | 39.2% (47) | 2.5% (3) | 0.0% (0) |
| M3 LLM + few-shot | **13.3% (16)** | 86.7% (104) | 17.5% (21) | 9.2% (11) | 2.5% (3) | 1.7% (2) |
| M4 cascade | **40.8% (49)** | 59.2% (71) | 59.2% (71) | 36.7% (44) | 3.3% (4) | 0.8% (1) |
| M5 type gate + LLM | **53.3% (64)** | 46.7% (56) | 71.7% (86) | 38.3% (46) | 15.0% (18) | 0.0% (0) |
| *average of rules (B1–B4)* | *48.5%* | *51.5%* | | | | |
| *average of AI (M1–M4)* | *34.7%* | *65.3%* | | | | |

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
| M1 LLM zero-shot | 9.2% (11) | 37.5% (45) | 26.7% (32) | 2.5% (3) | missed UPDATE: 49% of its mistakes |
| M2 LLM + candidates | 30.8% (37) | 6.7% (8) | 18.3% (22) | 2.5% (3) | false UPDATE: 53% of its mistakes |
| M3 LLM + few-shot | 5.0% (6) | 50.8% (61) | 4.2% (5) | 26.7% (32) | missed UPDATE: 59% of its mistakes |
| M4 cascade | 30.0% (36) | 9.2% (11) | 18.3% (22) | 1.7% (2) | false UPDATE: 51% of its mistakes |
| M5 type gate + LLM | 18.3% (22) | 7.5% (9) | 18.3% (22) | 2.5% (3) | false UPDATE: 39% of its mistakes |

*false UPDATE* = said UPDATE but it is really NEW (fooled by a look-alike) · *missed UPDATE* = it really replaces an old bulletin but the method said NEW/REDUNDANT · *wrong target* = said UPDATE correctly but named the wrong old bulletin · *other* = REDUNDANT confused with NEW or UPDATE.

### Conclusion

- **The bar to beat:** always answering UPDATE (B0 majority) already gets the label right 64.2% (77) of the time, because most test questions are UPDATEs - but it never names which old bulletin, so it is fully correct 0% of the time. A method is only useful if it clearly beats this; macro-F1 is the fairer score because it also rewards getting NEW and REDUNDANT right.
- **Most often right:** B5 type gate + BM25, 62.5% (75) correct.
- **Best on the main score (macro-F1):** B5 type gate + BM25, 0.536. Same method as above.
- **Least often right (not counting B0):** M3 LLM + few-shot, 13.3% (16) correct.
- **Main weakness of B5 type gate + BM25:** wrong target (UPDATE, but wrong old bulletin) - 49% of its mistakes.
- **AI vs rules** - each AI setup is compared with **B5 type gate + BM25**, the rule that scored best on the *practice* questions (chosen there so the comparison is not picked after seeing the test). "Significant" means p < 0.05 after correcting for the several comparisons:
  - M1 LLM zero-shot: significantly **less** often correct (24.2% (29) vs 62.5% (75), p = 0.000). On macro-F1 the difference is -0.193.
  - M2 LLM + candidates: significantly **less** often correct (41.7% (50) vs 62.5% (75), p = 0.000). On macro-F1 the difference is -0.249.
  - M3 LLM + few-shot: significantly **less** often correct (13.3% (16) vs 62.5% (75), p = 0.000). On macro-F1 the difference is -0.378.
  - M4 cascade: significantly **less** often correct (40.8% (49) vs 62.5% (75), p = 0.000). On macro-F1 the difference is -0.146.
  - M5 type gate + LLM: **not significantly different** in how often it is correct (53.3% (64) vs 62.5% (75), p = 0.061). On macro-F1 the difference is -0.087.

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
| M1 LLM zero-shot | 0.343 [0.28, 0.40] | 0.508 | 0.53 | 0.50 | 0.00 | 0.00 | 0.00 | 4.66 | 1060 | 120/120 |
| M2 LLM + candidates | 0.287 [0.24, 0.34] | 0.600 | 0.74 | 0.12 | 0.00 | 0.68 | 0.61 | 7.84 | 3044 | 119/120 |
| M3 LLM + few-shot | 0.157 [0.10, 0.22] | 0.175 | 0.32 | 0.10 | 0.05 | 0.69 | 0.14 | 8.52 | 8594 | 120/120 |
| M4 cascade | 0.390 [0.25, 0.55] | 0.592 | 0.73 | 0.15 | 0.29 | 0.67 | 0.57 | 7.53 | 2953 | 114/120 |
| M5 type gate + LLM | 0.448 [0.38, 0.51] | 0.717 | 0.80 | 0.55 | 0.00 | 0.68 | 0.60 | 6.89 | 2711 | 103/120 |

*s/decision and tokens/decision are averaged over all test cases, so the cascade's cost includes the cases it settled without the LLM. Latency is wall-clock on the local GPU and includes model load for the first call.*

## LLM reliability and speed (llama3.2:3b)

| condition | LLM calls | valid JSON | recovered JSON | invalid JSON | request failed | mean s | median s | slowest 10% s |
|---|---|---|---|---|---|---|---|---|
| M1 LLM zero-shot | 120 | 100.0% (120) | 0.0% (0) | 0.0% (0) | 0.0% (0) | 4.66 | 4.49 | 5.50 |
| M2 LLM + candidates | 120 | 99.2% (119) | 0.0% (0) | 0.0% (0) | 0.8% (1) | 7.90 | 7.54 | 10.31 |
| M3 LLM + few-shot | 120 | 100.0% (120) | 0.0% (0) | 0.0% (0) | 0.0% (0) | 8.52 | 8.52 | 10.35 |
| M4 cascade | 115 | 99.1% (114) | 0.0% (0) | 0.0% (0) | 0.9% (1) | 7.93 | 7.54 | 10.38 |
| M5 type gate + LLM | 120 | 85.8% (103) | 0.0% (0) | 0.0% (0) | 0.8% (1) | 8.02 | 7.61 | 10.53 |

*recovered* = valid only after cutting text around the JSON object (e.g. ```json fences). With schema-constrained JSON (the default) invalid JSON is practically impossible; run with `--free-json` to measure whether the model produces valid JSON by itself.

## Significance vs best baseline (B5 type gate + BM25, chosen on dev)

Correct = right label, and for UPDATE also the right target. Exact McNemar, Holm-adjusted across the comparisons. The macro-F1 difference uses a paired bootstrap.

| condition | only baseline right | only condition right | McNemar p | Holm p | ΔmacroF1 [95% CI] |
|---|---|---|---|---|---|
| M1 LLM zero-shot | 53 | 7 | 0.0000 | 0.0000 | -0.193 [-0.27, -0.11] |
| M2 LLM + candidates | 35 | 10 | 0.0002 | 0.0005 | -0.249 [-0.32, -0.17] |
| M3 LLM + few-shot | 64 | 5 | 0.0000 | 0.0000 | -0.378 [-0.45, -0.30] |
| M4 cascade | 36 | 10 | 0.0002 | 0.0005 | -0.146 [-0.30, +0.02] |
| M5 type gate + LLM | 20 | 9 | 0.0614 | 0.0614 | -0.087 [-0.16, -0.02] |

## Tuned parameters (from dev)

- B0 majority: label=UPDATE
- B1 metadata/title: t_title=0.7, t_body=1.01
- B2 cosine (e5): t_upd=0.9174, t_red=0.968
- B3 BM25: t_upd=0.2957, t_red=9000000000.0
- B4 reranker: t_upd=0.8884, t_red=0.9987
- M4 cascade: t_new=0.837036908672882

## Macro-F1 by input file type (test)

| condition | attachment (PDF/Word) | bulletin-md |
|---|---|---|
| B0 majority | 0.31 (n=37) | 0.23 (n=83) |
| B1 metadata/title | 0.33 (n=37) | 0.56 (n=83) |
| B2 cosine (e5) | 0.27 (n=37) | 0.46 (n=83) |
| B3 BM25 | 0.45 (n=37) | 0.43 (n=83) |
| B4 reranker | 0.27 (n=37) | 0.61 (n=83) |
| B5 type gate + BM25 | 0.45 (n=37) | 0.55 (n=83) |
| M1 LLM zero-shot | 0.23 (n=37) | 0.37 (n=83) |
| M2 LLM + candidates | 0.28 (n=37) | 0.28 (n=83) |
| M3 LLM + few-shot | 0.19 (n=37) | 0.14 (n=83) |
| M4 cascade | 0.28 (n=37) | 0.40 (n=83) |
| M5 type gate + LLM | 0.35 (n=37) | 0.46 (n=83) |

## Macro-F1 by sampling pool (test)

| condition | random | semantic | title |
|---|---|---|---|
| B0 majority | 0.19 (n=42) | 0.27 (n=25) | 0.30 (n=53) |
| B1 metadata/title | 0.82 (n=42) | 0.28 (n=25) | 0.27 (n=53) |
| B2 cosine (e5) | 0.42 (n=42) | 0.23 (n=25) | 0.33 (n=53) |
| B3 BM25 | 0.46 (n=42) | 0.26 (n=25) | 0.34 (n=53) |
| B4 reranker | 0.41 (n=42) | 0.34 (n=25) | 0.55 (n=53) |
| B5 type gate + BM25 | 0.52 (n=42) | 0.47 (n=25) | 0.52 (n=53) |
| M1 LLM zero-shot | 0.45 (n=42) | 0.29 (n=25) | 0.27 (n=53) |
| M2 LLM + candidates | 0.25 (n=42) | 0.25 (n=25) | 0.28 (n=53) |
| M3 LLM + few-shot | 0.17 (n=42) | 0.12 (n=25) | 0.16 (n=53) |
| M4 cascade | 0.60 (n=42) | 0.25 (n=25) | 0.27 (n=53) |
| M5 type gate + LLM | 0.38 (n=42) | 0.44 (n=25) | 0.51 (n=53) |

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
UPD    32   45    0
NEW    11   29    0
RED     0    3    0
```
**M2 LLM + candidates**
```
UPD    69    7    1
NEW    37    3    0
RED     3    0    0
```
**M3 LLM + few-shot**
```
UPD    16   15   46
NEW     6    3   31
RED     1    0    2
```
**M4 cascade**
```
UPD    66    8    3
NEW    36    4    0
RED     2    0    1
```
**M5 type gate + LLM**
```
UPD    68    8    1
NEW    22   18    0
RED     3    0    0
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
| M1 LLM zero-shot | 11 | 45 | 32 | 0 / 17 |
| M2 LLM + candidates | 37 | 8 | 22 | 4 / 3 |
| M3 LLM + few-shot | 6 | 61 | 5 | 0 / 18 |
| M4 cascade | 36 | 11 | 22 | 4 / 3 |
| M5 type gate + LLM | 22 | 9 | 22 | 2 / 4 |