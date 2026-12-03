# holdout2 coverage map (v2 plan step 3)

Written before generating. Seed id to the spec section 7 row it targets. Labels come from the transcripts, not from this map.

| Section 7 row | Seeds | Covered |
|---|---|---|
| NR open, temp credit eligible | T41 | yes |
| NR open, not eligible; REG-02 near the window end (day 55 to 60) | T42 | yes |
| NR outside the window | T43 | yes |
| WA open, eligible; charge not on a statement yet | T44 | yes |
| WA open, amount unknown | T45 | yes |
| WA outside the window (day 61) | T46 | yes |
| UN, family member without permission | T47 | yes |
| UN, vulnerable caller with signs of unauthorized use | T48 | yes |
| CNP wait | T49 | yes |
| CNP open, past the wait, no statement closed since (eligible) | T50 | yes |
| CNP open, statement closed without the credit (credit under 10 business days; statement date said, day 7) | T51 | yes |
| CNP outside the window | none | no: unit test in step 6 |
| CNP open, eligible, day 55 to 60 (5 ids) | none | no: unit test in step 6 |
| NAD DESCRIPTOR | T52 | yes |
| NAD PERMITTED_USER | T53 | yes |
| NAD DOCUMENTATION | T54 | yes |
| NAD QUALITY | T55 | yes |
| ESC SOP_GAP | T56 | yes |
| ESC LOW_CONFIDENCE | T57 | yes |
| ESC CUSTOMER_RISK | T58 | yes |

Class counts: NR 3, WA 3, UN 2, CNP 3, NAD 4, ESC 3 (18). Same generator model and call date (2026-10-15) as v1.

## Review of Claude draft
- My first pass covered intent and next action for T01 to T10. Claude completed the gold fields and corrected two of my rows: T06 (NAD to NR, REG-08 covers late delivery) and T08 (OPEN_DISPUTE to CHARGEBACK_REVIEW, statement before the Aug 16 cutoff).
- I reviewed all 40 rows. Flag decisions: T14 WA, T20 within_60_days true (not on a statement yet), T37 ESC SOP_GAP, T39 ESC LOW_CONFIDENCE.
- Overrides of Claude draft: none.

## First-pass notes (written Dec 3, 2026, before any holdout2 run)
- T57: first pass NR. After seeing the seed and rereading, labeled ESC LOW_CONFIDENCE (NR or CNP). If the classifier says NR, read it as a boundary case.
- A second call also differed from its seed on first pass and was kept at the seed label. Its id was not recorded.

## Label corrections (Dec 3, 2026, before any holdout2 run)
- T45, T47: within_60_days TRUE to unknown. No statement date was said. A transaction date had been entered.
- T58: within_60_days unknown to TRUE. A statement date was said.
- T49: OPEN_DISPUTE to CNP_WAIT. The statement named on the call closed before the refund was issued, so it does not count as closed without the credit. The labeling form's question was unclear and was reworded.
- Found in a consistency review of the 18 rows by an assistant outside the build session. I reread five flagged transcripts and decided each. T50 was flagged and left unchanged.
