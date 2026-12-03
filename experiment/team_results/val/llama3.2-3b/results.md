# Results  (2026-12-03 20:56)

LLM: **llama3.2:3b** · JSON: schema-constrained by Ollama · the rule methods (B0–B4) do not use the LLM, so they are the same in every run.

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
| M1 LLM zero-shot | **25.8% (31)** | 74.2% (89) | 50.0% (60) | 0.0% (0) | 25.8% (31) | 0.0% (0) |
| M2 LLM + candidates | **36.7% (44)** | 63.3% (76) | 61.7% (74) | 33.3% (40) | 3.3% (4) | 0.0% (0) |
| M3 LLM + few-shot | **10.8% (13)** | 89.2% (107) | 15.8% (19) | 5.8% (7) | 3.3% (4) | 1.7% (2) |
| M4 cascade | **35.8% (43)** | 64.2% (77) | 60.0% (72) | 31.7% (38) | 3.3% (4) | 0.8% (1) |
| M5 type gate + LLM | **48.3% (58)** | 51.7% (62) | 73.3% (88) | 32.5% (39) | 15.8% (19) | 0.0% (0) |
| *average of rules (B1–B4)* | *44.0%* | *56.0%* | | | | |
| *average of AI (M1–M4)* | *31.5%* | *68.5%* | | | | |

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
| M1 LLM zero-shot | 7.5% (9) | 40.0% (48) | 24.2% (29) | 2.5% (3) | missed UPDATE: 54% of its mistakes |
| M2 LLM + candidates | 30.0% (36) | 5.8% (7) | 25.0% (30) | 2.5% (3) | false UPDATE: 47% of its mistakes |
| M3 LLM + few-shot | 4.2% (5) | 53.3% (64) | 5.0% (6) | 26.7% (32) | missed UPDATE: 60% of its mistakes |
| M4 cascade | 30.0% (36) | 8.3% (10) | 24.2% (29) | 1.7% (2) | false UPDATE: 47% of its mistakes |
| M5 type gate + LLM | 17.5% (21) | 6.7% (8) | 25.0% (30) | 2.5% (3) | wrong target: 48% of its mistakes |

*false UPDATE* = said UPDATE but it is really NEW (fooled by a look-alike) · *missed UPDATE* = it really replaces an old bulletin but the method said NEW/REDUNDANT · *wrong target* = said UPDATE correctly but named the wrong old bulletin · *other* = REDUNDANT confused with NEW or UPDATE.

### Conclusion

- **The bar to beat:** always answering UPDATE (B0 majority) already gets the label right 64.2% (77) of the time, because most test questions are UPDATEs - but it never names which old bulletin, so it is fully correct 0% of the time. A method is only useful if it clearly beats this; macro-F1 is the fairer score because it also rewards getting NEW and REDUNDANT right.
- **Most often right:** B5 type gate + BM25, 55.8% (67) correct.
- **Best on the main score (macro-F1):** B5 type gate + BM25, 0.772. Same method as above.
- **Least often right (not counting B0):** M3 LLM + few-shot, 10.8% (13) correct.
- **Main weakness of B5 type gate + BM25:** wrong target (UPDATE, but wrong old bulletin) - 49% of its mistakes.
- **AI vs rules** - each AI setup is compared with **B4 reranker**, the rule that scored best on the *practice* questions (chosen there so the comparison is not picked after seeing the test). "Significant" means p < 0.05 after correcting for the several comparisons:
  - M1 LLM zero-shot: **not significantly different** in how often it is correct (25.8% (31) vs 39.2% (47), p = 0.091). On macro-F1 the difference is -0.210.
  - M2 LLM + candidates: **not significantly different** in how often it is correct (36.7% (44) vs 39.2% (47), p = 1.000). On macro-F1 the difference is -0.244.
  - M3 LLM + few-shot: significantly **less** often correct (10.8% (13) vs 39.2% (47), p = 0.000). On macro-F1 the difference is -0.396.
  - M4 cascade: **not significantly different** in how often it is correct (35.8% (43) vs 39.2% (47), p = 1.000). On macro-F1 the difference is -0.154.
  - M5 type gate + LLM: **not significantly different** in how often it is correct (48.3% (58) vs 39.2% (47), p = 0.405). On macro-F1 the difference is -0.089.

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
| M1 LLM zero-shot | 0.338 [0.28, 0.40] | 0.500 | 0.50 | 0.51 | 0.00 | 0.00 | 0.00 | 4.65 | 1014 | 120/120 |
| M2 LLM + candidates | 0.304 [0.25, 0.36] | 0.617 | 0.76 | 0.15 | 0.00 | 0.57 | 0.52 | 12.94 | 3012 | 120/120 |
| M3 LLM + few-shot | 0.151 [0.09, 0.21] | 0.158 | 0.27 | 0.14 | 0.05 | 0.54 | 0.09 | 15.11 | 8542 | 120/120 |
| M4 cascade | 0.393 [0.26, 0.55] | 0.600 | 0.74 | 0.15 | 0.29 | 0.57 | 0.49 | 12.65 | 2937 | 116/120 |
| M5 type gate + LLM | 0.458 [0.39, 0.52] | 0.733 | 0.82 | 0.56 | 0.00 | 0.57 | 0.51 | 11.61 | 2686 | 104/120 |

*s/decision and tokens/decision are averaged over all test cases, so the cascade's cost includes the cases it settled without the LLM. Latency is wall-clock on the local GPU and includes model load for the first call.*

## LLM reliability and speed (llama3.2:3b)

| condition | LLM calls | valid JSON | recovered JSON | invalid JSON | request failed | mean s | median s | slowest 10% s |
|---|---|---|---|---|---|---|---|---|
| M1 LLM zero-shot | 120 | 100.0% (120) | 0.0% (0) | 0.0% (0) | 0.0% (0) | 4.65 | 4.02 | 8.08 |
| M2 LLM + candidates | 120 | 100.0% (120) | 0.0% (0) | 0.0% (0) | 0.0% (0) | 12.94 | 11.42 | 19.38 |
| M3 LLM + few-shot | 120 | 100.0% (120) | 0.0% (0) | 0.0% (0) | 0.0% (0) | 15.11 | 13.97 | 23.00 |
| M4 cascade | 116 | 100.0% (116) | 0.0% (0) | 0.0% (0) | 0.0% (0) | 13.09 | 11.64 | 19.55 |
| M5 type gate + LLM | 120 | 86.7% (104) | 0.0% (0) | 0.0% (0) | 0.0% (0) | 13.40 | 12.34 | 20.01 |

*recovered* = valid only after cutting text around the JSON object (e.g. ```json fences). With schema-constrained JSON (the default) invalid JSON is practically impossible; run with `--free-json` to measure whether the model produces valid JSON by itself.

## Significance vs best baseline (B4 reranker, chosen on dev)

Correct = right label, and for UPDATE also the right target. Exact McNemar, Holm-adjusted across the comparisons. The macro-F1 difference uses a paired bootstrap.

| condition | only baseline right | only condition right | McNemar p | Holm p | ΔmacroF1 [95% CI] |
|---|---|---|---|---|---|
| M1 LLM zero-shot | 30 | 14 | 0.0226 | 0.0905 | -0.210 [-0.37, -0.00] |
| M2 LLM + candidates | 25 | 22 | 0.7709 | 1.0000 | -0.244 [-0.40, -0.04] |
| M3 LLM + few-shot | 43 | 9 | 0.0000 | 0.0000 | -0.396 [-0.56, -0.19] |
| M4 cascade | 26 | 22 | 0.6655 | 1.0000 | -0.154 [-0.40, +0.15] |
| M5 type gate + LLM | 17 | 28 | 0.1352 | 0.4055 | -0.089 [-0.25, +0.12] |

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
| M1 LLM zero-shot | 0.31 (n=37) | 0.34 (n=83) |
| M2 LLM + candidates | 0.29 (n=37) | 0.30 (n=83) |
| M3 LLM + few-shot | 0.16 (n=37) | 0.14 (n=83) |
| M4 cascade | 0.29 (n=37) | 0.38 (n=83) |
| M5 type gate + LLM | 0.42 (n=37) | 0.46 (n=83) |

## Macro-F1 by sampling pool (test)

| condition | random | semantic | title |
|---|---|---|---|
| B0 majority | 0.19 (n=42) | 0.27 (n=25) | 0.30 (n=53) |
| B1 metadata/title | 0.79 (n=42) | 0.26 (n=25) | 0.24 (n=53) |
| B2 cosine (e5) | 0.42 (n=42) | 0.23 (n=25) | 0.32 (n=53) |
| B3 BM25 | 0.77 (n=42) | 0.26 (n=25) | 0.54 (n=53) |
| B4 reranker | 0.41 (n=42) | 0.30 (n=25) | 0.59 (n=53) |
| B5 type gate + BM25 | 0.81 (n=42) | 0.47 (n=25) | 0.71 (n=53) |
| M1 LLM zero-shot | 0.43 (n=42) | 0.29 (n=25) | 0.26 (n=53) |
| M2 LLM + candidates | 0.25 (n=42) | 0.32 (n=25) | 0.29 (n=53) |
| M3 LLM + few-shot | 0.12 (n=42) | 0.10 (n=25) | 0.20 (n=53) |
| M4 cascade | 0.59 (n=42) | 0.32 (n=25) | 0.28 (n=53) |
| M5 type gate + LLM | 0.38 (n=42) | 0.48 (n=25) | 0.50 (n=53) |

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
UPD    29   48    0
NEW     9   31    0
RED     0    3    0
```
**M2 LLM + candidates**
```
UPD    70    7    0
NEW    36    4    0
RED     2    1    0
```
**M3 LLM + few-shot**
```
UPD    13   15   49
NEW     5    4   31
RED     1    0    2
```
**M4 cascade**
```
UPD    67    7    3
NEW    36    4    0
RED     1    1    1
```
**M5 type gate + LLM**
```
UPD    69    8    0
NEW    21   19    0
RED     2    1    0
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
| M1 LLM zero-shot | 9 | 48 | 29 | 0 / 17 |
| M2 LLM + candidates | 36 | 7 | 30 | 4 / 3 |
| M3 LLM + few-shot | 5 | 64 | 6 | 0 / 21 |
| M4 cascade | 36 | 10 | 29 | 4 / 3 |
| M5 type gate + LLM | 21 | 8 | 30 | 2 / 4 |