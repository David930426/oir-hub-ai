# Team results: the same experiment on different laptops

Made by `team_compare.py`. Test split, 120 cases, answer key labels_oir_total.csv. Reference laptop: **david**.

## 1 The laptops

| who | CPU | RAM | GPU | OS | Ollama |
|---|---|---|---|---|---|
| clau | 12th Gen Intel(R) Core(TM) i7-12650H 10 cores / 16 threads | 15.6 GB | NVIDIA GeForce RTX 3050 Laptop GPU, 4096 MiB, 592.00 | Windows 10 | 0.40.21 |
| david | 11th Gen Intel(R) Core(TM) i7-11370H @ 3.30GHz 4 cores / 8 threads | 24.0 GB (8 GB + 16 GB) | NVIDIA GeForce RTX 3070 Laptop GPU, 8192 MiB, 592.00 | Windows 11 | 0.40.18 |
| val | Apple M4 10 cores / 10 threads | 24.0 GB | Apple Silicon GPU (Metal, shares the RAM) | Darwin 24.5.0 | 0.40.19 |

Where the model ran (from `ollama ps`): clau / qwen3:4b: 56%/44% CPU/GPU; clau / phi4-mini: 57%/43% CPU/GPU; clau / llama3.2:3b: 46%/54% CPU/GPU; david / qwen3:4b: 100% GPU; david / phi4-mini: 100% GPU; david / llama3.2:3b: 100% GPU; val / qwen3:4b: 100% GPU; val / phi4-mini: 100% GPU; val / llama3.2:3b: 100% GPU.

## Data check

OK: the text rules (B0, B1, B3, B5) give exactly the same answers on every laptop as on david's, so all laptops read the same input files.

Neural rules (B2 e5, B4 reranker): a few answers differ because of float rounding on a near-tie between two almost identical old bulletins (different GPU or chip). Not a data problem:
- val / llama3.2-3b: B4 oir-136
- val / phi4-mini: B4 oir-136
- val / qwen3-4b: B4 oir-136

## 2 Accuracy - llama3.2-3b

| method | clau | david | val |
|---|---|---|---|
| B0 | 0.0% | 0.0% | 0.0% |
| B1 | 45.0% | 45.0% | 45.0% |
| B2 | 52.5% | 52.5% | 52.5% |
| B3 | 52.5% | 52.5% | 52.5% |
| B4 | 44.2% | 44.2% | 44.2% |
| B5 | 62.5% | 62.5% | 62.5% |
| M1 | 24.2% | 24.2% | 23.3% |
| M2 | 41.7% | 40.8% | 44.2% |
| M3 | 13.3% | 12.5% | 11.7% |
| M4 | 40.8% | 40.8% | 43.3% |
| M5 | 53.3% | 52.5% | 55.8% |

## 2 Accuracy - phi4-mini

| method | clau | david | val |
|---|---|---|---|
| B0 | 0.0% | 0.0% | 0.0% |
| B1 | 45.0% | 45.0% | 45.0% |
| B2 | 52.5% | 52.5% | 52.5% |
| B3 | 52.5% | 52.5% | 52.5% |
| B4 | 44.2% | 44.2% | 44.2% |
| B5 | 62.5% | 62.5% | 62.5% |
| M1 | 28.3% | 25.8% | 25.8% |
| M2 | 50.0% | 47.5% | 50.0% |
| M3 | 34.2% | 34.2% | 29.2% |
| M4 | 48.3% | 45.8% | 48.3% |
| M5 | 61.7% | 59.2% | 60.8% |

## 2 Accuracy - qwen3-4b

| method | clau | david | val |
|---|---|---|---|
| B0 | 0.0% | 0.0% | 0.0% |
| B1 | 45.0% | 45.0% | 45.0% |
| B2 | 52.5% | 52.5% | 52.5% |
| B3 | 52.5% | 52.5% | 52.5% |
| B4 | 44.2% | 44.2% | 44.2% |
| B5 | 62.5% | 62.5% | 62.5% |
| M1 | 29.2% | 30.0% | 30.0% |
| M2 | 67.5% | 64.2% | 63.3% |
| M3 | 56.7% | 55.8% | 57.5% |
| M4 | 65.0% | 61.7% | 61.7% |
| M5 | 72.5% | 71.7% | 70.8% |

## 3 Speed

Median seconds per LLM answer (M2, every test case calls the LLM). *LLM minutes* adds up the measured time of every LLM call of the run (M1-M5, dev and test, each call once). A call reused from the cache keeps the time measured when that laptop first made it, so this column is fair on every laptop. *Wall-clock minutes* is how long team_run.py took this time: shorter when saved answers were reused (a rerun).

| model | who | M2 median s | M2 slowest 10% s | valid JSON (M2) | LLM minutes | wall-clock minutes |
|---|---|---|---|---|---|---|
| llama3.2-3b | clau | 7.5 | 10.3 | 99.2% | 42.0 | 61.0 |
| llama3.2-3b | david | 3.9 | 4.5 | 99.2% | 21.2 | – |
| llama3.2-3b | val | 12.1 | 20.1 | 99.2% | 67.9 | 27.2 |
| phi4-mini | clau | 11.1 | 15.4 | 99.2% | 59.9 | 64.3 |
| phi4-mini | david | 4.7 | 5.5 | 100.0% | 25.0 | – |
| phi4-mini | val | 15.7 | 25.4 | 100.0% | 90.1 | 21.8 |
| qwen3-4b | clau | 26.4 | 42.7 | 98.3% | 134.4 | 158.6 |
| qwen3-4b | david | 6.3 | 8.6 | 98.3% | 34.5 | – |
| qwen3-4b | val | 25.8 | 37.8 | 99.2% | 122.3 | 37.7 |

## 4 Reproducibility: same answer as david?

Same answer = same label and same old bulletin. At temperature 0 a model should answer the same on every laptop; different GPUs, drivers or Ollama versions can still change a few answers.

| model | method | who | same answer | accuracy there vs here | only there right / only here right, p |
|---|---|---|---|---|---|
| llama3.2-3b | M2 | clau | 88.3% (106/120) | 41.7% vs 40.8% | 5 / 4, p = 1.000 |
| llama3.2-3b | M2 | val | 83.3% (100/120) | 44.2% vs 40.8% | 4 / 0, p = 0.125 |
| llama3.2-3b | M5 | clau | 88.3% (106/120) | 53.3% vs 52.5% | 5 / 4, p = 1.000 |
| llama3.2-3b | M5 | val | 85.8% (103/120) | 55.8% vs 52.5% | 4 / 0, p = 0.125 |
| phi4-mini | M2 | clau | 93.3% (112/120) | 50.0% vs 47.5% | 4 / 1, p = 0.375 |
| phi4-mini | M2 | val | 91.7% (110/120) | 50.0% vs 47.5% | 4 / 1, p = 0.375 |
| phi4-mini | M5 | clau | 94.2% (113/120) | 61.7% vs 59.2% | 4 / 1, p = 0.375 |
| phi4-mini | M5 | val | 93.3% (112/120) | 60.8% vs 59.2% | 3 / 1, p = 0.625 |
| qwen3-4b | M2 | clau | 90.8% (109/120) | 67.5% vs 64.2% | 7 / 3, p = 0.344 |
| qwen3-4b | M2 | val | 90.8% (109/120) | 63.3% vs 64.2% | 2 / 3, p = 1.000 |
| qwen3-4b | M5 | clau | 93.3% (112/120) | 72.5% vs 71.7% | 4 / 3, p = 1.000 |
| qwen3-4b | M5 | val | 91.7% (110/120) | 70.8% vs 71.7% | 2 / 3, p = 1.000 |
