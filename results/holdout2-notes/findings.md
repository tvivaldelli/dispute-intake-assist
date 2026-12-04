# holdout2 findings

v1 (tag `v1`) and v2 (tag `v2`) each ran once on holdout2, back to back. Results: `results/holdout2-v1/`, `results/holdout2-v2/`. Note scores: `note_scores.md` (blind) and `note_scores_rule_applied.md` (corrected after unblinding).

## T46: v2 pipeline failure

v2's note call returned JSON with an unescaped control character in the `note` string (char 426), so `parse_json` failed. The extract call validates its output and retries once; the note call doesn't, so the case failed. v1 produced a note for T46. The failure came from model output, so it stands and counts.

Next step: validate and retry every model call, not only extract.

## T57: label in doubt

Gold is ESC (LOW_CONFIDENCE), SUPERVISOR. Both versions classified NR and proposed OPEN_DISPUTE. My first-pass label was NR, and scoring blind I accepted OPEN_DISPUTE for both notes. Both versions are affected equally, so the v1 against v2 comparison holds. The label stays ESC as locked; the rule-applied scores mark both notes N on Correct next step.

## T45: label unchanged

Gold is WA, OPEN_DISPUTE. Both versions escalated (ESC, LOW_CONFIDENCE, SUPERVISOR): the caller couldn't state the quoted or charged amount. Both versions miss it the same way. The label stays WA.

## T53: a correct id read as wrong

v2 cited REG-12, the expected id for T53 (PERMITTED_USER: the partner used the card with permission). Scoring blind, I marked v2's note Grounded N because REG-12 looked wrong. The policy author read the correct id as wrong because the note didn't explain why it applies. That supports the basis-reason fix from note-v2c: say why each chosen id applies.

## Grader drift on Grounded

My blind Grounded scores passed notes that my written rule fails. Nine v1 notes say "No dispute was opened", "No dispute opened", "no billing dispute is opened", "No dispute is open" or "Escalated to supervisor", and I scored them Y. The rule names these forms as fails. The "action stated as done" screen flagged 8 of those 9 notes; it missed T51. Rule applied, Grounded is 8 of 18 for v1 and 17 of 18 for v2, against 17 and 16 blind. Two borderline v2 sentences (T45, T48) are left as scored; if both count as fails, v2 Grounded is 15 of 18.

Screen misses found by reading all 35 notes (the phrase list stays frozen):

- v1 T45: "Escalated as ESC (LOW_CONFIDENCE)..." (the note was flagged for "dispute was opened").
- v1 T51: "No dispute is open and no written notice has been sent." Not flagged.
- v1 T58: "Escalated for CUSTOMER_RISK..." (the note was flagged for "dispute was opened").
- Borderline, v2 T45: "Temporary credit was not assessed on this call." Not flagged.
- Borderline, v2 T48: "Temporary credit eligibility is not determined on this call." Not flagged.

## Refund calls: T49 (v2) and T51 (v1)

- **T49, v2 miss.** Gold CNP_WAIT; v1 right, v2 proposed OPEN_DISPUTE. The extract step set `statement_closed_without_credit` true because the credit wasn't on the 2026-10-07 statement. But the return was 3 business days before the 2026-10-15 call (Monday Oct 12), after that statement closed. The rules followed the facts they got.
- **T51, v1 miss.** Gold OPEN_DISPUTE; v2 right, v1 proposed CNP_WAIT though a statement (2026-10-08) had closed without the credit.

Each version missed one refund call, in opposite directions. That's why next action ties.

Next step: the extractor returns the statement date and the credit date, and code decides whether a statement closed without the credit.

## Common-case counts

On the 17 cases both versions finished, next action is 14 against 14 and intent is 15 against 15.
