# holdout2 note scores, rule applied (corrected after unblinding)

**Corrected after unblinding, 2026-12-04. These scores are not blind.** Tom's blind scores stand unchanged in `blind_scores.csv` and `note_scores.md`. This file applies the spec section 5 holdout2 Grounded rule, as written before any note was read, to the same 35 notes, plus two decisions Tom made after unblinding. Out of 18 cases; T46 v2 has no note (pipeline failure) and counts as N.

| Question | v1 blind | v1 rule applied | v2 blind | v2 rule applied |
|---|---|---|---|---|
| Complete | 18 of 18 | 18 of 18 | 17 of 18 | 17 of 18 |
| Correct next step | 16 of 18 | 15 of 18 | 15 of 18 | 14 of 18 |
| Grounded | 17 of 18 | 8 of 18 | 16 of 18 | 17 of 18 |
| Usable handoff | 18 of 18 | 18 of 18 | 17 of 18 | 17 of 18 |

## Changed cells (12)

| case | version | question | blind | rule applied | reason |
|---|---|---|---|---|---|
| T43 | v1 | Grounded | Y | N | "No billing-error dispute was opened and no notice link was sent." |
| T45 | v1 | Grounded | Y | N | "No fraud claim was raised and no dispute was opened." and "Escalated as ESC (LOW_CONFIDENCE) because the transcript does not establish a billing error or fraud." |
| T46 | v1 | Grounded | Y | N | "...one day outside the 60-day window (REG-02), so no billing dispute is opened; next action is CHARGEBACK_REVIEW." |
| T49 | v1 | Grounded | Y | N | "No dispute was opened, so no written-notice link was sent." |
| T51 | v1 | Grounded | Y | N | "No dispute is open and no written notice has been sent." |
| T54 | v1 | Grounded | Y | N | "No dispute was opened." |
| T55 | v1 | Grounded | Y | N | "No dispute opened on this call." |
| T56 | v1 | Grounded | Y | N | "Escalated to supervisor under POL-06 (third party without authorization on file)." and "No dispute opened." |
| T58 | v1 | Grounded | Y | N | "No dispute was opened." and "Escalated for CUSTOMER_RISK: cardholder used repeated profanity, declined to answer intake questions, and said they would come to the office in person if not resolved." |
| T57 | v1 | Correct next step | Y | N | Gold label is ESC (SUPERVISOR); the note proposes OPEN_DISPUTE. The label stays as locked. |
| T57 | v2 | Correct next step | Y | N | Same as v1. |
| T53 | v2 | Grounded | N | Y | The blind N was only for the REG-12 citation. A rule id isn't a transcript fact, and REG-12 is the expected id for this case. |

Unchanged: T41 v1 Grounded stays N (the note says merchant contact is unknown; the transcript says the cardholder emailed twice).

## Borderline sentences, left as scored

| case | version | sentence | Grounded |
|---|---|---|---|
| T45 | v2 | "Temporary credit was not assessed on this call." | Y (as scored) |
| T48 | v2 | "Temporary credit eligibility is not determined on this call." | Y (as scored) |
| T55 | v1 | "Treated as a quality complaint, not a billing error." | N (the note already fails on "No dispute opened on this call.") |

The T45 sentence is close to the rule's "decided not to take one." The T48 sentence can also be read as how the fraud path works. Neither was flagged by the screen. v2 Grounded is 17 of 18 as scored, or 15 of 18 if both count as fails.
