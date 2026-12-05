# Results  (2026-12-04 00:54)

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
| M1 LLM zero-shot | **29.2% (35)** | 70.8% (85) | 37.5% (45) | 0.0% (0) | 29.2% (35) | 0.0% (0) |
| M2 LLM + candidates | **67.5% (81)** | 32.5% (39) | 71.7% (86) | 44.2% (53) | 22.5% (27) | 0.8% (1) |
| M3 LLM + few-shot | **56.7% (68)** | 43.3% (52) | 68.3% (82) | 35.8% (43) | 20.0% (24) | 0.8% (1) |
| M4 cascade | **65.0% (78)** | 35.0% (42) | 69.2% (83) | 41.7% (50) | 21.7% (26) | 1.7% (2) |
| M5 type gate + LLM | **72.5% (87)** | 27.5% (33) | 76.7% (92) | 43.3% (52) | 28.3% (34) | 0.8% (1) |
| *average of rules (B1–B4)* | *48.5%* | *51.5%* | | | | |
| *average of AI (M1–M4)* | *58.2%* | *41.8%* | | | | |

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
| M1 LLM zero-shot | 3.3% (4) | 55.8% (67) | 8.3% (10) | 3.3% (4) | missed UPDATE: 79% of its mistakes |
| M2 LLM + candidates | 10.8% (13) | 15.8% (19) | 4.2% (5) | 1.7% (2) | missed UPDATE: 49% of its mistakes |
| M3 LLM + few-shot | 13.3% (16) | 16.7% (20) | 11.7% (14) | 1.7% (2) | missed UPDATE: 38% of its mistakes |
| M4 cascade | 11.7% (14) | 18.3% (22) | 4.2% (5) | 0.8% (1) | missed UPDATE: 52% of its mistakes |
| M5 type gate + LLM | 5.0% (6) | 16.7% (20) | 4.2% (5) | 1.7% (2) | missed UPDATE: 61% of its mistakes |

*false UPDATE* = said UPDATE but it is really NEW (fooled by a look-alike) · *missed UPDATE* = it really replaces an old bulletin but the method said NEW/REDUNDANT · *wrong target* = said UPDATE correctly but named the wrong old bulletin · *other* = REDUNDANT confused with NEW or UPDATE.

### Conclusion

- **The bar to beat:** always answering UPDATE (B0 majority) already gets the label right 64.2% (77) of the time, because most test questions are UPDATEs - but it never names which old bulletin, so it is fully correct 0% of the time. A method is only useful if it clearly beats this; macro-F1 is the fairer score because it also rewards getting NEW and REDUNDANT right.
- **Most often right:** M5 type gate + LLM, 72.5% (87) correct.
- **Best on the main score (macro-F1):** M5 type gate + LLM, 0.612. Same method as above.
- **Least often right (not counting B0):** M1 LLM zero-shot, 29.2% (35) correct.
- **Main weakness of M5 type gate + LLM:** missed UPDATE (really UPDATE, said NEW/REDUNDANT) - 61% of its mistakes.
- **AI vs rules** - each AI setup is compared with **B5 type gate + BM25**, the rule that scored best on the *practice* questions (chosen there so the comparison is not picked after seeing the test). "Significant" means p < 0.05 after correcting for the several comparisons:
  - M1 LLM zero-shot: significantly **less** often correct (29.2% (35) vs 62.5% (75), p = 0.000). On macro-F1 the difference is -0.302.
  - M2 LLM + candidates: **not significantly different** in how often it is correct (67.5% (81) vs 62.5% (75), p = 0.932). On macro-F1 the difference is +0.034.
  - M3 LLM + few-shot: **not significantly different** in how often it is correct (56.7% (68) vs 62.5% (75), p = 0.932). On macro-F1 the difference is +0.020.
  - M4 cascade: **not significantly different** in how often it is correct (65.0% (78) vs 62.5% (75), p = 0.932). On macro-F1 the difference is +0.056.
  - M5 type gate + LLM: **not significantly different** in how often it is correct (72.5% (87) vs 62.5% (75), p = 0.116). On macro-F1 the difference is +0.076.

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
| M1 LLM zero-shot | 0.234 [0.18, 0.29] | 0.375 | 0.22 | 0.48 | 0.00 | 0.00 | 0.00 | 12.11 | 1110 | 120/120 |
| M2 LLM + candidates | 0.570 [0.43, 0.73] | 0.717 | 0.77 | 0.65 | 0.29 | 0.91 | 0.69 | 29.64 | 3086 | 118/120 |
| M3 LLM + few-shot | 0.556 [0.40, 0.73] | 0.683 | 0.75 | 0.59 | 0.33 | 0.75 | 0.56 | 24.93 | 8320 | 119/120 |
| M4 cascade | 0.592 [0.43, 0.73] | 0.692 | 0.75 | 0.63 | 0.40 | 0.91 | 0.65 | 29.03 | 3023 | 114/120 |
| M5 type gate + LLM | 0.612 [0.48, 0.77] | 0.767 | 0.80 | 0.75 | 0.29 | 0.91 | 0.68 | 26.40 | 2792 | 104/120 |

*s/decision and tokens/decision are averaged over all test cases, so the cascade's cost includes the cases it settled without the LLM. Latency is wall-clock on the local GPU and includes model load for the first call.*

## LLM reliability and speed (qwen3:4b)

| condition | LLM calls | valid JSON | recovered JSON | invalid JSON | request failed | mean s | median s | slowest 10% s |
|---|---|---|---|---|---|---|---|---|
| M1 LLM zero-shot | 120 | 100.0% (120) | 0.0% (0) | 0.0% (0) | 0.0% (0) | 12.11 | 10.34 | 16.52 |
| M2 LLM + candidates | 120 | 98.3% (118) | 0.0% (0) | 0.0% (0) | 1.7% (2) | 30.14 | 26.42 | 42.74 |
| M3 LLM + few-shot | 120 | 99.2% (119) | 0.0% (0) | 0.0% (0) | 0.8% (1) | 25.14 | 19.88 | 38.36 |
| M4 cascade | 115 | 99.1% (114) | 0.0% (0) | 0.0% (0) | 0.9% (1) | 30.56 | 26.85 | 43.29 |
| M5 type gate + LLM | 120 | 86.7% (104) | 0.0% (0) | 0.0% (0) | 0.0% (0) | 30.46 | 27.11 | 43.29 |

*recovered* = valid only after cutting text around the JSON object (e.g. ```json fences). With schema-constrained JSON (the default) invalid JSON is practically impossible; run with `--free-json` to measure whether the model produces valid JSON by itself.

## Significance vs best baseline (B5 type gate + BM25, chosen on dev)

Correct = right label, and for UPDATE also the right target. Exact McNemar, Holm-adjusted across the comparisons. The macro-F1 difference uses a paired bootstrap.

| condition | only baseline right | only condition right | McNemar p | Holm p | ΔmacroF1 [95% CI] |
|---|---|---|---|---|---|
| M1 LLM zero-shot | 47 | 7 | 0.0000 | 0.0000 | -0.302 [-0.37, -0.23] |
| M2 LLM + candidates | 14 | 20 | 0.3915 | 0.9315 | +0.034 [-0.12, +0.20] |
| M3 LLM + few-shot | 21 | 14 | 0.3105 | 0.9315 | +0.020 [-0.14, +0.19] |
| M4 cascade | 17 | 20 | 0.7428 | 0.9315 | +0.056 [-0.11, +0.20] |
| M5 type gate + LLM | 7 | 19 | 0.0290 | 0.1158 | +0.076 [-0.07, +0.23] |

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
| M1 LLM zero-shot | 0.13 (n=37) | 0.27 (n=83) |
| M2 LLM + candidates | 0.38 (n=37) | 0.61 (n=83) |
| M3 LLM + few-shot | 0.35 (n=37) | 0.59 (n=83) |
| M4 cascade | 0.37 (n=37) | 0.63 (n=83) |
| M5 type gate + LLM | 0.38 (n=37) | 0.66 (n=83) |

## Macro-F1 by sampling pool (test)

| condition | random | semantic | title |
|---|---|---|---|
| B0 majority | 0.19 (n=42) | 0.27 (n=25) | 0.30 (n=53) |
| B1 metadata/title | 0.82 (n=42) | 0.28 (n=25) | 0.27 (n=53) |
| B2 cosine (e5) | 0.42 (n=42) | 0.23 (n=25) | 0.33 (n=53) |
| B3 BM25 | 0.46 (n=42) | 0.26 (n=25) | 0.34 (n=53) |
| B4 reranker | 0.41 (n=42) | 0.34 (n=25) | 0.55 (n=53) |
| B5 type gate + BM25 | 0.52 (n=42) | 0.47 (n=25) | 0.52 (n=53) |
| M1 LLM zero-shot | 0.23 (n=42) | 0.27 (n=25) | 0.17 (n=53) |
| M2 LLM + candidates | 0.50 (n=42) | 0.31 (n=25) | 0.57 (n=53) |
| M3 LLM + few-shot | 0.82 (n=42) | 0.31 (n=25) | 0.40 (n=53) |
| M4 cascade | 0.82 (n=42) | 0.31 (n=25) | 0.49 (n=53) |
| M5 type gate + LLM | 0.53 (n=42) | 0.43 (n=25) | 0.62 (n=53) |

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
UPD    10   67    0
NEW     4   35    1
RED     0    3    0
```
**M2 LLM + candidates**
```
UPD    58   16    3
NEW    13   27    0
RED     2    0    1
```
**M3 LLM + few-shot**
```
UPD    57   18    2
NEW    16   24    0
RED     2    0    1
```
**M4 cascade**
```
UPD    55   17    5
NEW    14   26    0
RED     1    0    2
```
**M5 type gate + LLM**
```
UPD    57   17    3
NEW     6   34    0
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
| M1 LLM zero-shot | 4 | 67 | 10 | 0 / 20 |
| M2 LLM + candidates | 13 | 19 | 5 | 2 / 6 |
| M3 LLM + few-shot | 16 | 20 | 14 | 2 / 6 |
| M4 cascade | 14 | 22 | 5 | 2 / 6 |
| M5 type gate + LLM | 6 | 20 | 5 | 0 / 7 |