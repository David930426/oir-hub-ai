# Team results: the same experiment on different laptops

Made by `team_compare.py`. Test split, 120 cases, answer key labels_oir_total.csv. Reference laptop: **david**.

## 1 The laptops

| who | CPU | RAM | GPU | OS | Ollama |
|---|---|---|---|---|---|
| david | 11th Gen Intel(R) Core(TM) i7-11370H @ 3.30GHz 4 cores / 8 threads | 23.7 GB | NVIDIA GeForce RTX 3070 Laptop GPU, 8192 MiB, 592.00 | Windows 11 | 0.40.18 |

## 2 Accuracy - llama3.2-3b

| method | david |
|---|---|
| B0 | 0.0% |
| B1 | 45.0% |
| B2 | 52.5% |
| B3 | 52.5% |
| B4 | 44.2% |
| B5 | 62.5% |
| M1 | 24.2% |
| M2 | 40.8% |
| M3 | 12.5% |
| M4 | 40.8% |
| M5 | 52.5% |

## 2 Accuracy - phi4-mini

| method | david |
|---|---|
| B0 | 0.0% |
| B1 | 45.0% |
| B2 | 52.5% |
| B3 | 52.5% |
| B4 | 44.2% |
| B5 | 62.5% |
| M1 | 25.8% |
| M2 | 47.5% |
| M3 | 34.2% |
| M4 | 45.8% |
| M5 | 59.2% |

## 2 Accuracy - qwen3-4b

| method | david |
|---|---|
| B0 | 0.0% |
| B1 | 45.0% |
| B2 | 52.5% |
| B3 | 52.5% |
| B4 | 44.2% |
| B5 | 62.5% |
| M1 | 30.0% |
| M2 | 64.2% |
| M3 | 55.8% |
| M4 | 61.7% |
| M5 | 71.7% |

## 3 Speed

Median seconds per LLM answer (M2, every test case calls the LLM) and the whole run.py run.

| model | who | M2 median s | M2 slowest 10% s | valid JSON (M2) | whole run, minutes |
|---|---|---|---|---|---|
| llama3.2-3b | david | 3.9 | 4.5 | 99.2% | – |
| phi4-mini | david | 4.7 | 5.5 | 100.0% | – |
| qwen3-4b | david | 6.3 | 8.6 | 98.3% | – |

## 4 Reproducibility: same answer as david?

Same answer = same label and same old bulletin. At temperature 0 a model should answer the same on every laptop; different GPUs, drivers or Ollama versions can still change a few answers.

| model | method | who | same answer | accuracy there vs here | only there right / only here right, p |
|---|---|---|---|---|---|
