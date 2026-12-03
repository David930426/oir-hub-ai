# Probe experiments - phi4-mini (M2 setting, 120 test cases)

## A1 Unrelated candidates (correct answer: NEW for every case)

| answer | share |
|---|---|
| NEW | 15.8% (19) |
| UPDATE | 84.2% (101) |
| REDUNDANT | 0.0% (0) |

A model that reads the candidates should answer NEW; the UPDATE share is its bias toward UPDATE. Slots chosen for UPDATE: C1: 101.

## A2 Reversed candidate order

| | original order | reversed order |
|---|---|---|
| exact accuracy | 47.5% (57) | 33.3% (40) |
| answered UPDATE | 95.8% (115) | 90.8% (109) |
| slots chosen | C1: 106, C2: 4, C4: 1, C5: 4 | C1: 54, C2: 2, C3: 10, C4: 5, C5: 38 |

- Same label in both orders: 91.7% (110)
- UPDATE in both orders: 107 cases; same old bulletin named: 38.3% (41); same slot but a different bulletin (follows position): 43.0% (46)
- Exact McNemar, original vs reversed: only original right 24, only reversed right 7, p = 0.0033

