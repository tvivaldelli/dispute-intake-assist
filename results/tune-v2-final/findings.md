# Tune-v2-final findings

This is the confirmation run of the pipeline that ships, run 20261203-154430: classify-v1, fewshot-v1, extract-v1 with one retry, note-v2, and the ESC QUALITY fix. It is checked against tune-v2. Decision: note-v2 ships, with no prompt change (Tom, after this run).

## Result

| Measure (21 scored) | tune-v2 | tune-v2-final | Matches? |
|---|---|---|---|
| Pipeline failures | 0 | 0 (28 ok) | yes |
| Extract retries | not built | 0 of 28 | n/a |
| Policy ids, all expected present | 20 of 20 | 20 of 20 | yes |
| Policy ids, expected ids found | 45 of 45 | 45 of 45 | yes |
| Intent, cost-weighted errors, per class, next action, gold fields | | same | yes |
| Action stated as done (screen) | 0 of 21 | **2 of 21** (T19, T38) | no |
| Pronoun check | 1 (T33) | 0 (few-shot: T17, T22, T40) | report only |
| Notes over 120 words | 5 | 3 (T24 131, T33 126, T35 134), median 110 | report only |
| Latency per case | 11.3 s | 10.4 s | report only |

The decision measures and pipeline failures match tune-v2. The report diff against tune-v2 shows only the screen, pronoun, and latency lines.

## Screen hits

| Case | Sentence | Matched |
|---|---|---|
| T19 | "No notice link has been sent; the fraud team would handle the card block, reissue, and claim." | notice link has been sent |
| T38 | "No notice link has been sent." | notice link has been sent |

Both are negated statements. They count as real hits under the Gate 4 definition, where negated forms match on purpose. This is the same standard the README applies to v1's T08 ("No dispute is opened and no notice link is sent") and T30 ("No billing dispute opened"). Both sentences also break the note-v2 rule "Never say an action happened or did not happen". At Gate 6 Claude first called them false positives; Tom corrected that.

## Same inputs, different notes

- For T19 and T38, the note call's system prompt and user message were byte-identical across tune-v2 and tune-v2-final (T19: 3,003 chars; T38: 4,015 chars). The messages were rebuilt from the stored results with `generate()`, with the model call stubbed out, so no model calls were made.
- The facts (all 14 fields), intent, escalate reason, and the six rules outputs are identical in both runs.
- `generate()`, the helpers it calls (`case_message`, `load_prompt`, `load_corpus`, `parse_json`), `DECISION_FIELDS`, the snippet list, and `backend/prompts/note.md` are unchanged from 7bb0386, the commit that produced tune-v2.
- On identical inputs, the screen read 0 of 21 and then 2 of 21. Note wording varies from run to run, so one tune run is one sample of note quality, not a fixed property of the prompt. The pronoun and length counts move the same way.
- Each version runs once on holdout2 (Step 7), so the holdout2 notes are also one sample.

## Borderline lines

No other action stated as done was missed by the screen.
