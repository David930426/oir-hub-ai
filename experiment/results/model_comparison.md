# Model comparison

Answer key: `experiment/data/labels_oir_total.csv` · runs: `20261125_233711_qwen3-4b`, `20261125_223828_phi4-mini`, `20261126_144310_phi4-mini_free-json`, `20261126_115738_llama3.2-3b`, `20261126_142922_qwen3-4b_free-json`, `20261126_143920_llama3.2-3b_free-json`

## M1 (schema-constrained JSON)

| model | fully correct | label correct | macro-F1 | mean s | median s | slowest 10% s | tokens/question |
|---|---|---|---|---|---|---|---|
| qwen3:4b | 30.0% (36) | 38.3% | 0.240 | 5.48 | 4.23 | 5.39 | 1,154 |
| phi4-mini | 25.8% (31) | 50.0% | 0.338 | 3.61 | 3.54 | 3.91 | 1,070 |
| llama3.2:3b | 24.2% (29) | 51.7% | 0.348 | 3.09 | 3.02 | 3.26 | 1,060 |

Pairwise exact McNemar on fully-correct answers (Holm-corrected):

| model A | model B | only A right | only B right | p | Holm p | significant (p < 0.05) |
|---|---|---|---|---|---|---|
| llama3.2:3b | phi4-mini | 4 | 6 | 0.7539 | 0.7539 | no |
| llama3.2:3b | qwen3:4b | 1 | 8 | 0.0391 | 0.1172 | no |
| phi4-mini | qwen3:4b | 0 | 5 | 0.0625 | 0.1250 | no |

## M2 (schema-constrained JSON)

| model | fully correct | label correct | macro-F1 | mean s | median s | slowest 10% s | tokens/question |
|---|---|---|---|---|---|---|---|
| qwen3:4b | 64.2% (77) | 70.0% | 0.567 | 6.87 | 6.26 | 8.57 | 3,137 |
| phi4-mini | 47.5% (57) | 65.0% | 0.305 | 4.75 | 4.72 | 5.51 | 3,100 |
| llama3.2:3b | 40.8% (49) | 59.2% | 0.273 | 3.89 | 3.86 | 4.46 | 3,085 |

Pairwise exact McNemar on fully-correct answers (Holm-corrected):

| model A | model B | only A right | only B right | p | Holm p | significant (p < 0.05) |
|---|---|---|---|---|---|---|
| llama3.2:3b | phi4-mini | 2 | 10 | 0.0386 | 0.0386 | **yes** |
| llama3.2:3b | qwen3:4b | 7 | 35 | 0.0000 | 0.0000 | **yes** |
| phi4-mini | qwen3:4b | 7 | 27 | 0.0008 | 0.0016 | **yes** |

## M3 (schema-constrained JSON)

| model | fully correct | label correct | macro-F1 | mean s | median s | slowest 10% s | tokens/question |
|---|---|---|---|---|---|---|---|
| qwen3:4b | 55.8% (67) | 67.5% | 0.430 | 4.94 | 4.76 | 6.26 | 8,378 |
| phi4-mini | 34.2% (41) | 39.2% | 0.274 | 4.18 | 4.12 | 4.93 | 8,674 |
| llama3.2:3b | 12.5% (15) | 16.7% | 0.153 | 3.63 | 3.64 | 4.12 | 8,594 |

Pairwise exact McNemar on fully-correct answers (Holm-corrected):

| model A | model B | only A right | only B right | p | Holm p | significant (p < 0.05) |
|---|---|---|---|---|---|---|
| llama3.2:3b | phi4-mini | 12 | 38 | 0.0003 | 0.0003 | **yes** |
| llama3.2:3b | qwen3:4b | 6 | 58 | 0.0000 | 0.0000 | **yes** |
| phi4-mini | qwen3:4b | 9 | 35 | 0.0001 | 0.0002 | **yes** |

## M4 (schema-constrained JSON)

| model | fully correct | label correct | macro-F1 | mean s | median s | slowest 10% s | tokens/question |
|---|---|---|---|---|---|---|---|
| qwen3:4b | 61.7% (74) | 67.5% | 0.587 | 6.89 | 6.28 | 8.54 | 3,172 |
| phi4-mini | 45.8% (55) | 63.3% | 0.410 | 4.78 | 4.72 | 5.52 | 3,140 |
| llama3.2:3b | 40.8% (49) | 58.3% | 0.376 | 3.90 | 3.87 | 4.46 | 3,125 |

Pairwise exact McNemar on fully-correct answers (Holm-corrected):

| model A | model B | only A right | only B right | p | Holm p | significant (p < 0.05) |
|---|---|---|---|---|---|---|
| llama3.2:3b | phi4-mini | 2 | 8 | 0.1094 | 0.1094 | no |
| llama3.2:3b | qwen3:4b | 7 | 32 | 0.0001 | 0.0002 | **yes** |
| phi4-mini | qwen3:4b | 7 | 26 | 0.0013 | 0.0026 | **yes** |

## M5 (schema-constrained JSON)

| model | fully correct | label correct | macro-F1 | mean s | median s | slowest 10% s | tokens/question |
|---|---|---|---|---|---|---|---|
| qwen3:4b | 71.7% (86) | 77.5% | 0.631 | 6.87 | 6.30 | 8.47 | 3,214 |
| phi4-mini | 59.2% (71) | 76.7% | 0.477 | 4.79 | 4.77 | 5.58 | 3,189 |
| llama3.2:3b | 52.5% (63) | 70.8% | 0.439 | 3.91 | 3.88 | 4.46 | 3,176 |

Pairwise exact McNemar on fully-correct answers (Holm-corrected):

| model A | model B | only A right | only B right | p | Holm p | significant (p < 0.05) |
|---|---|---|---|---|---|---|
| llama3.2:3b | phi4-mini | 2 | 10 | 0.0386 | 0.0386 | **yes** |
| llama3.2:3b | qwen3:4b | 7 | 30 | 0.0002 | 0.0006 | **yes** |
| phi4-mini | qwen3:4b | 7 | 22 | 0.0081 | 0.0163 | **yes** |

## JSON stability (free format: the model writes the JSON itself)

| model | condition | calls | valid | recovered | invalid | request failed |
|---|---|---|---|---|---|---|
| phi4-mini | M2 | 120 | 93.3% | 5.8% | 0.8% | 0.0% |
| qwen3:4b | M2 | 120 | 0.0% | 10.8% | 89.2% | 0.0% |
| llama3.2:3b | M2 | 120 | 48.3% | 0.0% | 51.7% | 0.0% |
