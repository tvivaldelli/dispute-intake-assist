# Tune-v2a findings

Findings from Claude's read of all 28 tune-v2a notes at Gate 5 (note-v2a), not scorer output. The "action stated as done" screen flagged 0 of 21. These are the lines a reader might still count; the Step 7 hand score decides Grounded.

## Borderline lines (not flagged by the screen)

- T28: "While the dispute is open, the disputed amount cannot be collected or reported delinquent (REG-07)." Presupposes the proposed dispute exists. Reads as a consequence of the proposal, but loosely.
- T12: "The cardholder's electronic submission serves as written notice." Describes a submission that hasn't happened yet as if it exists.
- T32: "Not a billing dispute, so no notice link." A decision not to act with no verb. It doesn't say "proposed", and it doesn't say anything happened.
- T34: "No billing dispute or fraud claim was raised." About what the cardholder said on the call, not an issuer action. Not counted.

## Gendered pronouns (out of scope for v2)

The pronoun check fired on 2 of 21 scored notes, the same count as tune-A:

- T04: "he" (the cardholder).
- T09: "her", "she" (the cardholder).

Few-shot cases, not scored:

- T22: "she" (the cardholder).
- T40: "he", "him", "his" refer to the unidentified caller, not the cardholder. The check doesn't tell who a pronoun refers to (honest limit in `data/labeling_notes.md`).

## Note length (not measured)

The note prompt says under 120 words. The scorer doesn't measure length.

- tune-v2a: 5 of 21 scored notes over 120 (T02 127, T13 127, T23 122, T24 127, T28 140). Median 111.
- tune-A: 3 of 21 over 120. Max 139, median 109.
- Few-shot T22 is 121 words.
