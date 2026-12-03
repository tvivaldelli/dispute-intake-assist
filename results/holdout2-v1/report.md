# Score: holdout2-v1

Clean cases: 18 (few-shot excluded: none)
Gold-field cases: 18 (none scored on intent only)

## 1. Intent confusion (actual rows, predicted columns)

| actual \ predicted | NR | WA | UN | CNP | NAD | ESC | total |
|---|---|---|---|---|---|---|---|
| **NR** | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| **WA** | 0 | 2 | 0 | 0 | 0 | 1 | 3 |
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
| WA | 3 | 2 |
| UN | 2 | 2 |
| CNP | 3 | 3 |
| NAD | 4 | 4 |
| ESC | 3 | 2 |

## 4-8. Headline counts

- Pipeline failures: 0
- UN caught: 2 of 2
- Disputes caught (NR/WA/UN/CNP not predicted NAD): 11 of 11
- Temp-credit precision: 3 of 4 predicted true
- Escalations: 3 predicted ESC, 1 on clear cases (gold not ESC)
- Next action: 15 of 18
- Policy ids, all expected present: 1 of 18
- Policy ids, expected ids found: 18 of 38
- Action stated as done (screen, section 13): 9 of 18

## 9. Gold fields

| field | matches |
|---|---|
| amount_disputed | 14 of 18 |
| within_60_days | 18 of 18 |
| temp_credit_eligible | 15 of 18 |
| notice_link_sent | 15 of 18 |

## 10. Checks fired

- gendered pronoun in note: 2

## 11. Cost and latency

- Cost: $0.0328 total, $0.0018 per case
- Latency: 168.8s total, 9.4s per case

## 12. Policy-id recall (report only)

All expected ids present: 1 of 18

| id | expected | predicted | found |
|---|---|---|---|
| T41 | REG-08, POL-04, POL-02 | POL-04, REG-08, REG-01 | 2 of 3 |
| T42 | REG-08, POL-04, REG-02 | POL-04, REG-08, REG-01 | 2 of 3 |
| T43 | REG-02, POL-05 | REG-08 | 0 of 2 |
| T44 | REG-01, POL-04, POL-02 | POL-04, REG-01 | 2 of 3 |
| T45 | REG-01, POL-04 | POL-06, REG-01 | 1 of 2 |
| T46 | REG-02, POL-05 | REG-02 | 1 of 2 |
| T47 | REG-12, POL-01 | POL-01 | 1 of 2 |
| T48 | REG-12, POL-01 | POL-01, REG-01 | 1 of 2 |
| T49 | REG-10, POL-03 | POL-03 | 1 of 2 |
| T50 | REG-10, POL-03, POL-04, POL-02 | POL-03, POL-04, REG-02 | 2 of 4 |
| T51 | REG-10, POL-03, POL-04 | POL-03 | 1 of 3 |
| T52 | REG-01 | REG-01 | 1 of 1 |
| T53 | REG-12 | REG-01, REG-13 | 0 of 1 |
| T54 | REG-11 | REG-01 | 0 of 1 |
| T55 | REG-13, REG-08 | REG-13 | 1 of 2 |
| T56 | POL-06, REG-08 | POL-06, REG-01 | 1 of 2 |
| T57 | REG-08, REG-10 | POL-04, REG-08 | 1 of 2 |
| T58 | POL-06 | REG-01 | 0 of 1 |

## 13. Action stated as done (screen, report only; the hand score decides Grounded)

Notes flagged: 9 of 18

| id | matched phrases |
|---|---|
| T43 | dispute was opened; notice link was sent |
| T45 | dispute was opened |
| T46 | dispute is opened |
| T49 | dispute was opened; notice link was sent |
| T50 | notice link sent |
| T54 | dispute was opened |
| T55 | dispute opened |
| T56 | dispute opened; Escalated to supervisor |
| T58 | dispute was opened |

## Misses

| id | field | gold | predicted |
|---|---|---|---|
| T43 | amount_disputed | 365 | n/a |
| T45 | amount_disputed | unknown | n/a |
| T45 | intent | WA | ESC |
| T45 | next_action | OPEN_DISPUTE | SUPERVISOR |
| T45 | notice_link_sent | TRUE | False |
| T45 | temp_credit_eligible | FALSE | n/a |
| T51 | amount_disputed | 560 | n/a |
| T51 | next_action | OPEN_DISPUTE | CNP_WAIT |
| T51 | notice_link_sent | TRUE | False |
| T51 | temp_credit_eligible | FALSE | n/a |
| T57 | amount_disputed | n/a | 240.0 |
| T57 | intent | ESC | NR |
| T57 | next_action | SUPERVISOR | OPEN_DISPUTE |
| T57 | notice_link_sent | FALSE | True |
| T57 | temp_credit_eligible | n/a | True |

## Policy-id misses

| id | missing | predicted |
|---|---|---|
| T41 | POL-02 | POL-04, REG-08, REG-01 |
| T42 | REG-02 | POL-04, REG-08, REG-01 |
| T43 | REG-02, POL-05 | REG-08 |
| T44 | POL-02 | POL-04, REG-01 |
| T45 | POL-04 | POL-06, REG-01 |
| T46 | POL-05 | REG-02 |
| T47 | REG-12 | POL-01 |
| T48 | REG-12 | POL-01, REG-01 |
| T49 | REG-10 | POL-03 |
| T50 | REG-10, POL-02 | POL-03, POL-04, REG-02 |
| T51 | REG-10, POL-04 | POL-03 |
| T53 | REG-12 | REG-01, REG-13 |
| T54 | REG-11 | REG-01 |
| T55 | REG-08 | REG-13 |
| T56 | REG-08 | POL-06, REG-01 |
| T57 | REG-10 | POL-04, REG-08 |
| T58 | POL-06 | REG-01 |
