# Cross-language improvements - qwen3:4b

English input, Chinese knowledge base. The LLM variant is chosen on dev; test is reported once. Chinese-input M5 on test: 71.7%.

| variant | dev (80) | test (120) | test vs E0: only variant right / only E0 right, p |
|---|---|---|---|
| E0 search in English (M5-en) | 46.2% | 55.0% | – |
| E1 search with Chinese translation, LLM reads English | 51.2% | 65.0% | 19 / 7, p = 0.0290 |
| E2 everything in Chinese translation | 60.0% | 62.5% | 19 / 10, p = 0.1360 |
| E3 both searches alternating, LLM reads English **(chosen on dev)** | 62.5% | 63.3% | 16 / 6, p = 0.0525 |
| B5p best rule on Chinese translation | 47.5% | 49.2% | 16 / 23, p = 0.3368 |

## Is the right old bulletin among the 5 candidates?

| search | dev | test |
|---|---|---|
| English search | 64.8% (35/54) | 68.8% (55/80) |
| Chinese-translation search | 85.2% (46/54) | 91.2% (73/80) |
| both, alternating | 83.3% (45/54) | 86.2% (69/80) |

The English inputs are translations of the Chinese originals, so the Chinese translation is a round trip and may recover some original wording: E1-E3 and B5p are slightly optimistic.

