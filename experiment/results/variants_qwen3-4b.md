# Improvement variants - qwen3:4b

Exact accuracy. The variant is chosen on dev; test is reported once for that choice.

| variant | dev (80) | test (120) | test vs M5: only variant right / only M5 right, p |
|---|---|---|---|
| M5 | 67.5% (54) | 71.7% (86) | – |
| H1 (chosen on dev) | 68.8% (55) | 71.7% (86) | 0 / 0, p = 1.0000 |
| H2 | 66.2% (53) | 70.0% (84) | 1 / 3, p = 0.6250 |
| H3 | 66.2% (53) | 70.0% (84) | 1 / 3, p = 0.6250 |
