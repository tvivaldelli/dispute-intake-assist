# Tune-v2 findings

Findings from Claude's read of all 28 tune-v2 notes at Gate 6 (extract-v1, note-v2), not scorer output. Scorer headline: policy ids 20 of 20 cases and 45 of 45 ids, action stated as done (screen) 0 of 21, every other measure unchanged from tune-v2a.

## What 20 of 20 does and doesn't show

- The basis table was written from the spec, and the tune labels were aligned to it at Gates 1 and 2. On tune, policy-id recall mostly tests whether the extractor finds the facts that pick the right row.
- Tune has no CHARGEBACK_REVIEW case and no NAD PERMITTED_USER case. Both ESC cases are unscored (T38 intent only, T39 few-shot). REG-02 near the window end appears once (T02, 57 days). The unit tests cover these rows; holdout2 measures them.

## Pre-run note fix (note-v2, before any tune run)

A 2-case smoke run (T01, T23) of the first note-v2 draft listed payload fields in the note: "Rules return amount_disputed n/a and temp_credit_eligible n/a. Notice link sent: false." The last phrase matches the frozen screen. The line "Report them as given" was replaced with "mention them only in plain words where the next agent needs them ... Don't list field names or values." note-v2 had no results folder yet, so the version was not bumped. tune-v2 ran on the fixed prompt.

## Borderline lines (not flagged by the screen)

- T04 and T12: "The cardholder's electronic submission serves as the written notice." Describes a submission that hasn't happened yet as if it exists. Same line as T12 in tune-v2a.
- T39 (few-shot): "No temporary credit determination was made." States that a decision did not happen.
- T24: "The dispute is not final until the cardholder submits it through the link." Reads as process. Not counted.

## Notes that argue with the basis

- T33 and T35 (NAD QUALITY) cite REG-08 as the rules chose (section 7 QUALITY row: REG-13, REG-08), then say "REG-08 covers non-delivery, not quality, so it does not apply." The model read the REG-08 snippet and rejected the basis it was given. Decision (Gate 6): keep the table; rules return a one-line reason per id, and the note explains the basis from it.

## Basis not explained

- T02: REG-02 was added because the call is 57 days after the statement. The note says "The 60-day window is confirmed (REG-02)" and doesn't say the window is nearly closed, which is why the id is there.

## System wording in the note

- T20: "The 60-day window is confirmed by the rules."
- T32: "Nothing relevant is unknown."

## Out of scope for v2

- Gendered pronouns: the check fired on 1 of 21 scored notes (T33, "He"). Few-shot: T17, T22, T40 (T40's include the unidentified caller).
- Note length: 5 of 21 scored notes over 120 words (T04 124, T24 132, T28 121, T33 139, T35 137), the same count as tune-v2a. Not measured by the scorer.

## Implementation notes

- A second CHECK_TYPES line, "nad_subtype unknown", names the check from Gate 6 decision 2. It didn't fire on tune.
- The extract validator accepts written_notice_received false (spec section 2 allows it), though the prompt asks for true or unknown.
- CNP_WAIT fires when statement_closed_without_credit is unknown; only a known true blocks the wait. This matches T23's gold.
- ESC: a NAD QUALITY candidate added both REG-13 and REG-08 in tune-v2. Fixed after Gate 6 to REG-13 only (first regulation in the row, Gate 1). No tune case exercises it.
