# Probe experiments - llama3.2:3b (M2 setting, 120 test cases)

## A1 Unrelated candidates (correct answer: NEW for every case)

| answer | share |
|---|---|
| NEW | 15.0% (18) |
| UPDATE | 85.0% (102) |
| REDUNDANT | 0.0% (0) |

A model that reads the candidates should answer NEW; the UPDATE share is its bias toward UPDATE. Slots chosen for UPDATE: C1: 84, C3: 3, C4: 2, C5: 13.

## A2 Reversed candidate order

| | original order | reversed order |
|---|---|---|
| exact accuracy | 40.8% (49) | 25.0% (30) |
| answered UPDATE | 91.7% (110) | 90.0% (108) |
| slots chosen | C1: 102, C2: 2, C4: 2, C5: 5 | C1: 59, C2: 2, C3: 3, C4: 13, C5: 31 |

- Same label in both orders: 87.5% (105)
- UPDATE in both orders: 102 cases; same old bulletin named: 27.5% (28); same slot but a different bulletin (follows position): 52.9% (54)
- Exact McNemar, original vs reversed: only original right 26, only reversed right 7, p = 0.0013

3 cases had a failed call in at least one probe (counted as NEW).

