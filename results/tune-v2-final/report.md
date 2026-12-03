# Score: tune-v2-final

Clean cases: 21 (few-shot excluded: T03, T14, T17, T22, T29, T39, T40)
Gold-field cases: 20 (T38 scored on intent only)

## 1. Intent confusion (actual rows, predicted columns)

| actual \ predicted | NR | WA | UN | CNP | NAD | ESC | total |
|---|---|---|---|---|---|---|---|
| **NR** | 4 | 0 | 0 | 0 | 0 | 0 | 4 |
| **WA** | 0 | 4 | 0 | 0 | 0 | 0 | 4 |
| **UN** | 0 | 0 | 4 | 0 | 0 | 0 | 4 |
| **CNP** | 0 | 0 | 0 | 4 | 0 | 0 | 4 |
| **NAD** | 0 | 0 | 0 | 0 | 4 | 0 | 4 |
| **ESC** | 0 | 0 | 0 | 0 | 0 | 1 | 1 |

## 2. Cost-weighted errors (illustrative: C=$5, H=$50, X=$500)

C: 0, H: 0, X: 0, n/a (ESC, outside the grid): 0
Total: $0

## 3. Per class

| class | cases | correct |
|---|---|---|
| NR | 4 | 4 |
| WA | 4 | 4 |
| UN | 4 | 4 |
| CNP | 4 | 4 |
| NAD | 4 | 4 |
| ESC | 1 | 1 |

## 4-8. Headline counts

- Pipeline failures: 0
- UN caught: 4 of 4
- Disputes caught (NR/WA/UN/CNP not predicted NAD): 16 of 16
- Temp-credit precision: 4 of 4 predicted true
- Escalations: 1 predicted ESC, 0 on clear cases (gold not ESC)
- Next action: 20 of 20
- Policy ids, all expected present: 20 of 20
- Policy ids, expected ids found: 45 of 45
- Action stated as done (screen, section 13): 2 of 21

## 9. Gold fields

| field | matches |
|---|---|
| amount_disputed | 20 of 20 |
| within_60_days | 20 of 20 |
| temp_credit_eligible | 20 of 20 |
| notice_link_sent | 20 of 20 |

## 10. Checks fired

- none

## 11. Cost and latency

- Cost: $0.0420 total, $0.0020 per case
- Latency: 218.5s total, 10.4s per case

## 12. Policy-id recall (report only)

All expected ids present: 20 of 20

| id | expected | predicted | found |
|---|---|---|---|
| T01 | REG-08, POL-04, POL-02 | REG-08, POL-04, POL-02 | 3 of 3 |
| T02 | REG-08, REG-02, POL-04 | REG-08, POL-04, REG-02 | 3 of 3 |
| T04 | REG-08, POL-04 | REG-08, POL-04 | 2 of 2 |
| T06 | REG-08, POL-04, POL-02 | REG-08, POL-04, POL-02 | 3 of 3 |
| T09 | REG-01, POL-04, POL-02 | REG-01, POL-04, POL-02 | 3 of 3 |
| T11 | REG-01, POL-04 | REG-01, POL-04 | 2 of 2 |
| T12 | REG-01, POL-04 | REG-01, POL-04 | 2 of 2 |
| T13 | REG-01, POL-04, POL-02 | REG-01, POL-04, POL-02 | 3 of 3 |
| T16 | REG-12, POL-01 | REG-12, POL-01 | 2 of 2 |
| T19 | REG-12, POL-01 | REG-12, POL-01 | 2 of 2 |
| T20 | REG-12, POL-01 | REG-12, POL-01 | 2 of 2 |
| T21 | REG-12, POL-01 | REG-12, POL-01 | 2 of 2 |
| T23 | REG-10, POL-03 | REG-10, POL-03 | 2 of 2 |
| T24 | REG-10, POL-03, POL-04 | REG-10, POL-03, POL-04 | 3 of 3 |
| T27 | REG-10, POL-03 | REG-10, POL-03 | 2 of 2 |
| T28 | REG-10, POL-03, POL-04 | REG-10, POL-03, POL-04 | 3 of 3 |
| T32 | REG-11 | REG-11 | 1 of 1 |
| T33 | REG-13, REG-08 | REG-13, REG-08 | 2 of 2 |
| T34 | REG-01 | REG-01 | 1 of 1 |
| T35 | REG-13, REG-08 | REG-13, REG-08 | 2 of 2 |

## 13. Action stated as done (screen, report only; the hand score decides Grounded)

Notes flagged: 2 of 21

| id | matched phrases |
|---|---|
| T19 | notice link has been sent |
| T38 | notice link has been sent |

## Misses

none

## Policy-id misses

none
