# Tune-v2c findings

These findings come from Claude's read of all 28 tune-v2c notes at Gate 6 (extract-v1 with one retry, note-v2c), not from scorer output. Run 20261203-143052 had 28 ok, 0 failed, and 0 extract retries.

## Verdict: fail. note-v2 ships.

Tom set the bar before the run and said to decide by the bar, not by judgment. Every item had to hold.

| Item | Bar | tune-v2c | Result |
|---|---|---|---|
| Decision measures | Same as tune-v2 (policy ids 20 of 20 and 45 of 45, screen 0) | Same. The report diff against tune-v2 shows only cost and latency lines | pass |
| Pronoun check | 2 or fewer | 1 (T35) | pass |
| Notes over 120 words | 6 or fewer | **10** | **fail** |
| T33 and T35 don't argue with REG-08 | Claude's read | They don't. T33: "A quality complaint on accepted food is not a billing error (REG-08)." T35: "This is a quality complaint on accepted work, not a billing error" | pass |
| T02 states the deadline and days left | Claude's read | "Written notice must be received by October 18, 2026, computed from the August 19 statement date, so 3 days remain." | pass |
| No computed date outside a REG-02 reason | Claude's read | None found. T23 and T27 no longer compute follow-up day counts | pass |
| Pipeline failures | 0, with retries reported | 0 failures, 0 retries | pass |

Because one item failed, v2c doesn't ship, and there is no v2d. note-v2 ships with these changes kept:
- the rules changes (the ESC QUALITY candidate maps to REG-13 only, and each id gets a basis reason)
- the extract retry

The note call gets the same inputs it got in tune-v2. The basis reasons stay in the result JSON under `rules.outputs.basis`. One tune run, in `results/tune-v2-final/`, checks the pipeline that ships against tune-v2.

## Length and pronoun data (21 scored notes)

| Run | Notes over 120 words | Median words | Pronoun check (scored) | Pronoun check (few-shot) |
|---|---|---|---|---|
| tune-v2 (note-v2) | 5: T04 124, T24 132, T28 121, T33 139, T35 137 | 106 | 1: T33 | T17, T22, T40 |
| tune-v2b | 14: T01 127, T02 123, T09 135, T13 132, T16 128, T19 131, T20 132, T21 150, T24 131, T27 137, T28 134, T32 130, T33 148, T35 135 | 130 | 6: T09, T11, T19, T21, T32, T34 | T17, T40 |
| tune-v2c | 10: T04 121, T09 124, T16 126, T19 122, T20 130, T21 137, T24 139, T28 141, T33 133, T35 140 | 117 | 1: T35 | T40 |

- tune-v2b had one pipeline failure (T39, few-shot). The extract returned `candidate_intents` keyed by escalate reason. The retry was added for v2c and is unit-tested. It didn't fire on tune.
- Giving the note basis reasons added words. "One short clause per id" (v2c) recovered some of the length that v2b lost, but not enough to pass. The overrun is spread across intents and isn't limited to the multi-id cases.
- Pronouns rose in v2b. The v2c rules ("Don't mention rules, the payload, fields, or the system." and the dates rule) brought them back down to tune-v2's level. The run doesn't show which line did it.

## Basis fixes: next steps (not in v2)

What v2c fixed, which note-v2 leaves open:
1. **Notes argue with the basis (T33, T35).** Under note-v2, the note reads the REG-08 snippet and rejects the id it was given. A one-line reason per id stops that: in v2c, both notes explain REG-08 as "quality is not a billing error".
2. **Basis not explained (T02).** Under note-v2, the note says the window is confirmed but doesn't say it is nearly closed. The REG-02 reason gives the deadline (statement date plus 60 days) and the days left, and v2c stated both.
3. **Computed dates.** Without a rule against it, the note computes dates and day counts that the call never gave (v2b: T23, T27). v2c's rule, "only dates and day counts said in the transcript or given in a basis reason", held on every tune note.

What a next iteration has to solve:
- **Length.** The basis has to fit the 120-word limit. Options to test on tune:
  - cap the basis at one clause in total, not one per id
  - drop the restated payload facts (temporary credit, window) when a reason already covers them
  - raise the length limit, if Tom decides 120 words is the wrong bar for multi-id cases
- **Ids dropped from the text.** In some v2c notes, the basis is given in words but no id is cited: T02, T04, T23, and T35 ("Basis: the cardholder tried in good faith ... The quality-versus-billing-error distinction is also noted."). The scorer counts ids found in the payload, not the note, so this doesn't show up in policy-id recall. A note check for ids that are expected but not cited would catch it.
- **T35's REG-08 line is vague.** "The quality-versus-billing-error distinction is also noted" doesn't argue, but it doesn't explain the basis either.

## Borderline lines (not flagged by the screen)

- T38: "Temporary credit eligibility is not yet determined." This states that a decision hasn't happened yet.
- T14 (few-shot): "will be the written notice." This uses the modal skip, so it isn't counted.
- No action stated as done was missed by the screen.

## Other observations

- T39 (few-shot, unscored): this run's extract chose ESC candidates CNP and NR, which gives REG-10 and REG-08. The label is REG-10 alone. ESC candidates vary from run to run, and no scored tune case exercises them. holdout2 will measure them.
- Cost was $0.0021 per case and latency 11.4 s. Per call: classify $0.00076 / 1.67 s, extract $0.00051 / 3.56 s, note $0.00084 / 6.21 s.
