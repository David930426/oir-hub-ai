# Cross-language test - llama3.2:3b (120 test cases)

Input announcement translated to English by qwen3:4b; the knowledge base stays Chinese. Both columns use the same first 2000 characters of each input. Thresholds and the type gate come from the Chinese dev split.

| method | Chinese input | English input | change | only zh right / only en right, p |
|---|---|---|---|---|
| B1 metadata/title | 45.0% | 33.3% | -11.7 | 34 / 20, p = 0.0759 |
| B2 cosine (e5) | 52.5% | 33.3% | -19.2 | 43 / 20, p = 0.0052 |
| B3 BM25 | 50.8% | 31.7% | -19.2 | 44 / 21, p = 0.0059 |
| B4 reranker | 44.2% | 32.5% | -11.7 | 34 / 20, p = 0.0759 |
| B5 type gate + BM25 | 60.8% | 31.7% | -29.2 | 43 / 8, p = 0.0000 |
| M2 LLM + candidates | 41.7% | 23.3% | -18.3 | 27 / 5, p = 0.0001 |
| M5 type gate + LLM | 53.3% | 23.3% | -30.0 | 41 / 5, p = 0.0000 |
| M5-en gate with English words + LLM | – | 35.8% | – | – |

## Is the right old bulletin among the LLM's candidates? (e5 retrieval)

| | Chinese input | English input |
|---|---|---|
| top-5 | 87.5% (70/80) | 68.8% (55/80) |
| top-10 | 88.8% (71/80) | 77.5% (62/80) |

Translations: 0 of 120 still contain more than 5% Chinese characters (check runs/crosslang_translations.csv).

