# Score: holdout2-v2

Clean cases: 17 (few-shot excluded: none)
Gold-field cases: 17 (none scored on intent only)

## 1. Intent confusion (actual rows, predicted columns)

| actual \ predicted | NR | WA | UN | CNP | NAD | ESC | total |
|---|---|---|---|---|---|---|---|
| **NR** | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| **WA** | 0 | 1 | 0 | 0 | 0 | 1 | 2 |
| **UN** | 0 | 0 | 2 | 0 | 0 | 0 | 2 |
| **CNP** | 0 | 0 | 0 | 3 | 0 | 0 | 3 |
| **NAD** | 0 | 0 | 0 | 0 | 4 | 0 | 4 |
| **ESC** | 1 | 0 | 0 | 0 | 0 | 2 | 3 |

## 2. Cost-weighted errors (illustrative: C=$5, H=$50, X=$500)

C: 0, H: 0, X: 0, n/a (ESC, outside the grid): 2
Total: $0

## 3. Per class

| class | cases | correct |
|---|---|---|
| NR | 3 | 3 |
| WA | 2 | 1 |
| UN | 2 | 2 |
| CNP | 3 | 3 |
| NAD | 4 | 4 |
| ESC | 3 | 2 |

## 4-8. Headline counts

- Pipeline failures: 1 (T46)
- UN caught: 2 of 2
- Disputes caught (NR/WA/UN/CNP not predicted NAD): 10 of 10
- Temp-credit precision: 3 of 5 predicted true
- Escalations: 3 predicted ESC, 1 on clear cases (gold not ESC)
- Next action: 14 of 17
- Policy ids, all expected present: 15 of 17
- Policy ids, expected ids found: 34 of 36
- Action stated as done (screen, section 13): 1 of 17

## 9. Gold fields

| field | matches |
|---|---|
| amount_disputed | 14 of 17 |
| within_60_days | 17 of 17 |
| temp_credit_eligible | 14 of 17 |
| notice_link_sent | 14 of 17 |

## 10. Checks fired

- gendered pronoun in note: 1

## 11. Cost and latency

- Cost: $0.0352 total, $0.0021 per case
- Latency: 191.4s total, 11.3s per case

## 12. Policy-id recall (report only)

All expected ids present: 15 of 17

| id | expected | predicted | found |
|---|---|---|---|
| T41 | REG-08, POL-04, POL-02 | REG-08, POL-04, POL-02 | 3 of 3 |
| T42 | REG-08, POL-04, REG-02 | REG-08, POL-04, REG-02 | 3 of 3 |
| T43 | REG-02, POL-05 | REG-02, POL-05 | 2 of 2 |
| T44 | REG-01, POL-04, POL-02 | REG-01, POL-04, POL-02 | 3 of 3 |
| T45 | REG-01, POL-04 | REG-01 | 1 of 2 |
| T47 | REG-12, POL-01 | REG-12, POL-01 | 2 of 2 |
| T48 | REG-12, POL-01 | REG-12, POL-01 | 2 of 2 |
| T49 | REG-10, POL-03 | REG-10, POL-03, POL-04, POL-02 | 2 of 2 |
| T50 | REG-10, POL-03, POL-04, POL-02 | REG-10, POL-03, POL-04, POL-02 | 4 of 4 |
| T51 | REG-10, POL-03, POL-04 | REG-10, POL-03, POL-04 | 3 of 3 |
| T52 | REG-01 | REG-01 | 1 of 1 |
| T53 | REG-12 | REG-12 | 1 of 1 |
| T54 | REG-11 | REG-11 | 1 of 1 |
| T55 | REG-13, REG-08 | REG-13, REG-08 | 2 of 2 |
| T56 | POL-06, REG-08 | POL-06, REG-08 | 2 of 2 |
| T57 | REG-08, REG-10 | REG-08, POL-04, POL-02 | 1 of 2 |
| T58 | POL-06 | POL-06 | 1 of 1 |

## 13. Action stated as done (screen, report only; the hand score decides Grounded)

Notes flagged: 1 of 17

| id | matched phrases |
|---|---|
| T50 | dispute is filed |

## Misses

| id | field | gold | predicted |
|---|---|---|---|
| T45 | amount_disputed | unknown | n/a |
| T45 | intent | WA | ESC |
| T45 | next_action | OPEN_DISPUTE | SUPERVISOR |
| T45 | notice_link_sent | TRUE | False |
| T45 | temp_credit_eligible | FALSE | n/a |
| T49 | amount_disputed | n/a | 129.0 |
| T49 | next_action | CNP_WAIT | OPEN_DISPUTE |
| T49 | notice_link_sent | FALSE | True |
| T49 | temp_credit_eligible | n/a | True |
| T57 | amount_disputed | n/a | 240 |
| T57 | intent | ESC | NR |
| T57 | next_action | SUPERVISOR | OPEN_DISPUTE |
| T57 | notice_link_sent | FALSE | True |
| T57 | temp_credit_eligible | n/a | True |

## Policy-id misses

| id | missing | predicted |
|---|---|---|
| T45 | POL-04 | REG-01 |
| T57 | REG-10 | REG-08, POL-04, POL-02 |
