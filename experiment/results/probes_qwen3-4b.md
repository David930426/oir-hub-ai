# Probe experiments - qwen3:4b (M2 setting, 120 test cases)

## A1 Unrelated candidates (correct answer: NEW for every case)

| answer | share |
|---|---|
| NEW | 96.7% (116) |
| UPDATE | 2.5% (3) |
| REDUNDANT | 0.8% (1) |

A model that reads the candidates should answer NEW; the UPDATE share is its bias toward UPDATE. Slots chosen for UPDATE: C1: 1, C3: 2, C5: 1.

## A2 Reversed candidate order

| | original order | reversed order |
|---|---|---|
| exact accuracy | 63.3% (76) | 60.0% (72) |
| answered UPDATE | 65.0% (78) | 55.8% (67) |
| slots chosen | C1: 60, C2: 8, C3: 6, C4: 4, C5: 3 | C1: 5, C2: 3, C3: 7, C4: 10, C5: 52 |

- Same label in both orders: 75.8% (91)
- UPDATE in both orders: 58 cases; same old bulletin named: 89.7% (52); same slot but a different bulletin (follows position): 3.4% (2)
- Exact McNemar, original vs reversed: only original right 16, only reversed right 12, p = 0.5716

1 cases had a failed call in at least one probe (counted as NEW).

