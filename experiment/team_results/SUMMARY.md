# Team results: the same experiment on different laptops

Made by `team_compare.py`. Test split, 120 cases, answer key labels_oir_total.csv. Reference laptop: **david**.

## 1 The laptops

| who | CPU | RAM | GPU | OS | Ollama |
|---|---|---|---|---|---|
| clau | 12th Gen Intel(R) Core(TM) i7-12650H 10 cores / 16 threads | 15.6 GB | NVIDIA GeForce RTX 3050 Laptop GPU, 4096 MiB, 592.00 | Windows 10 | 0.40.19 |
| david | 11th Gen Intel(R) Core(TM) i7-11370H @ 3.30GHz 4 cores / 8 threads | 23.7 GB | NVIDIA GeForce RTX 3070 Laptop GPU, 8192 MiB, 592.00 | Windows 11 | 0.40.18 |
| val | Apple M4 10 cores / 10 threads | 24.0 GB | Apple Silicon GPU (Metal, shares the RAM) | Darwin 24.5.0 | 0.40.19
Warning: client version is 0.40.10 |

Where the model ran (from `ollama ps`): clau / qwen3:4b: 56%/44% CPU/GPU; val / qwen3:4b: 100% GPU; val / phi4-mini: 100% GPU; val / llama3.2:3b: 100% GPU.

## Data check

**Not comparable:** the rule methods (B0-B5) give different answers than on david's laptop, so these runs read different input files. Their accuracy and reproducibility rows below must not be used; their speed can be. Fix: see TEAM_GUIDE.md, 'If team_run.py stops'.

- val / llama3.2-3b: 132 rule answers differ
- val / phi4-mini: 132 rule answers differ
- val / qwen3-4b: 132 rule answers differ

## 2 Accuracy - llama3.2-3b

| method | david | val |
|---|---|---|
| B0 | 0.0% | 0.0% |
| B1 | 45.0% | 42.5% |
| B2 | 52.5% | 47.5% |
| B3 | 52.5% | 46.7% |
| B4 | 44.2% | 39.2% |
| B5 | 62.5% | 55.8% |
| M1 | 24.2% | 25.8% |
| M2 | 40.8% | 36.7% |
| M3 | 12.5% | 10.8% |
| M4 | 40.8% | 35.8% |
| M5 | 52.5% | 48.3% |

## 2 Accuracy - phi4-mini

| method | david | val |
|---|---|---|
| B0 | 0.0% | 0.0% |
| B1 | 45.0% | 42.5% |
| B2 | 52.5% | 47.5% |
| B3 | 52.5% | 46.7% |
| B4 | 44.2% | 39.2% |
| B5 | 62.5% | 55.8% |
| M1 | 25.8% | 26.7% |
| M2 | 47.5% | 42.5% |
| M3 | 34.2% | 27.5% |
| M4 | 45.8% | 41.7% |
| M5 | 59.2% | 53.3% |

## 2 Accuracy - qwen3-4b

| method | clau | david | val |
|---|---|---|---|
| B0 | 0.0% | 0.0% | 0.0% |
| B1 | 45.0% | 45.0% | 42.5% |
| B2 | 52.5% | 52.5% | 47.5% |
| B3 | 52.5% | 52.5% | 46.7% |
| B4 | 44.2% | 44.2% | 39.2% |
| B5 | 62.5% | 62.5% | 55.8% |
| M1 | 29.2% | 30.0% | 29.2% |
| M2 | 67.5% | 64.2% | 55.8% |
| M3 | 56.7% | 55.8% | 51.7% |
| M4 | 65.0% | 61.7% | 55.0% |
| M5 | 72.5% | 71.7% | 63.3% |

## 3 Speed

Median seconds per LLM answer (M2, every test case calls the LLM) and the whole run.py run.

| model | who | M2 median s | M2 slowest 10% s | valid JSON (M2) | whole run, minutes |
|---|---|---|---|---|---|
| llama3.2-3b | david | 3.9 | 4.5 | 99.2% | – |
| llama3.2-3b | val | 11.4 | 19.4 | 100.0% | 2.5 |
| phi4-mini | david | 4.7 | 5.5 | 100.0% | – |
| phi4-mini | val | 15.3 | 25.0 | 100.0% | 85.3 |
| qwen3-4b | clau | 26.4 | 42.7 | 98.3% | 158.6 |
| qwen3-4b | david | 6.3 | 8.6 | 98.3% | – |
| qwen3-4b | val | 25.8 | 37.9 | 97.5% | 158.2 |

## 4 Reproducibility: same answer as david?

Same answer = same label and same old bulletin. At temperature 0 a model should answer the same on every laptop; different GPUs, drivers or Ollama versions can still change a few answers.

| model | method | who | same answer | accuracy there vs here | only there right / only here right, p |
|---|---|---|---|---|---|
| llama3.2-3b | M2 | val | 70.8% (85/120) | 36.7% vs 40.8% | 4 / 9, p = 0.267 |
| llama3.2-3b | M5 | val | 73.3% (88/120) | 48.3% vs 52.5% | 4 / 9, p = 0.267 |
| phi4-mini | M2 | val | 80.0% (96/120) | 42.5% vs 47.5% | 5 / 11, p = 0.210 |
| phi4-mini | M5 | val | 81.7% (98/120) | 53.3% vs 59.2% | 4 / 11, p = 0.118 |
| qwen3-4b | M2 | clau | 90.8% (109/120) | 67.5% vs 64.2% | 7 / 3, p = 0.344 |
| qwen3-4b | M2 | val | 81.7% (98/120) | 55.8% vs 64.2% | 2 / 12, p = 0.013 |
| qwen3-4b | M5 | clau | 93.3% (112/120) | 72.5% vs 71.7% | 4 / 3, p = 1.000 |
| qwen3-4b | M5 | val | 82.5% (99/120) | 63.3% vs 71.7% | 2 / 12, p = 0.013 |
