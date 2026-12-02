# Dispute Intake Assist: v2 plan

For Claude Code. Follow CLAUDE.md "How we work": show the plan for each step, one logical change per commit, stop at every gate, Tom drives every push.

## Goal

Show one measured improvement loop. v1 found the weak spot: right decision, wrong or missing basis. Policy-id recall was 2 of 12 on the holdout and 6 of 20 on tune. Five of 12 holdout notes stated a proposed action as done. v2 fixes both and measures the change on a fresh holdout that neither version has seen.

Two changes, in this order:

1. **Proposal wording.** Action definitions say what is proposed, not what is done. Small change, known cause (the note prompt copies the spec's past-tense wording).
2. **Model extracts facts, rules decide.** The model extracts facts. Code picks next_action, policy_ids, within_60_days, temp_credit_eligible, and notice_link_sent from a policy basis table. The note cites only the ids the rules chose.

Classification is at the ceiling on tune and holdout. Don't touch the classifier prompt or few-shot set.

## Timebox and stop rule

- Target: done by end of day Fri Dec 4, 2026.
- If change 2 isn't passing on tune by early afternoon Fri Dec 4, stop. Ship change 1 alone through steps 7 and 8, and list change 2 under "What I'd change next."
- No new features beyond this plan. Anything else found goes into findings or README "next," not into code.

## Rules for this work (add to CLAUDE.md in step 0)

- v1 is frozen. Tag it `v1` at the end of step 3 and never change that code.
- v2 work happens on branch `v2`.
- The original holdout is never rerun. Its results and labels stay exactly as published.
- A new holdout (`holdout2`) is generated, labeled, and locked before any v2 code is written.
- Nobody reads holdout2 model outputs until v2 is frozen. Then v1 runs on it once and v2 runs on it once, back to back.
- All v2 iteration happens on tune only.
- Committed reports are never overwritten. New scoring writes new files.

---

## Step 0. Branch and working agreement

- Create branch `v2`.
- Update CLAUDE.md: replace "Rules from here on" with the rules above. Keep the v1 freeze and holdout facts.
- Commit: `CLAUDE.md: v2 working rules`.

**Gate 0.** Show the CLAUDE.md diff.

## Step 1. Policy basis table (spec only, no code)

Add spec section 7, "Policy basis (v2)," written from spec sections 1 and 3. This table is policy. The model's job becomes extracting the facts that pick a row.

Draft to start from:

| Intent | Next action rule | Policy ids |
|---|---|---|
| NR | OPEN_DISPUTE if within_60_days is true or unknown. CHARGEBACK_REVIEW if false. | Open: REG-08, POL-04, plus POL-02 if temp_credit_eligible. Outside: REG-02, POL-05. |
| WA | Same as NR. | Open: REG-01, POL-04, plus POL-02 if temp_credit_eligible. Outside: REG-02, POL-05. |
| UN | FRAUD_TRANSFER. | REG-12, POL-01. |
| CNP | CNP_WAIT if the credit is dated under 10 business days before the call and no statement closed without it. Otherwise OPEN_DISPUTE, or CHARGEBACK_REVIEW if outside the window. | Wait: REG-10, POL-03. Open: REG-10, POL-03, POL-04, plus POL-02 if eligible (see decision below). |
| NAD | nad_subtype DESCRIPTOR, PERMITTED_USER, or DOCUMENTATION: RESOLVE_ON_CALL. QUALITY: CLAIMS_DEFENSES. | DESCRIPTOR: REG-01. PERMITTED_USER: REG-12. DOCUMENTATION: REG-11. QUALITY: REG-13, REG-08. |
| ESC | SUPERVISOR. | SOP_GAP: POL-06 plus the regulation for the underlying issue. LOW_CONFIDENCE: the regulations for the candidate intents. CUSTOMER_RISK: POL-06. Max 3 ids. |

Derived fields:

- within_60_days: true if call date minus statement date is 60 days or less. True if the charge hasn't appeared on a statement yet. Otherwise unknown.
- temp_credit_eligible: if next_action is OPEN_DISPUTE, true when amount_disputed is a number under 250, false when 250 or more or unknown. Otherwise n/a.
- notice_link_sent: keep the field name so the scorer and gold labels still compare. Redefine it as "notice link proposed": true when next_action is OPEN_DISPUTE.
- Business days for CNP_WAIT: weekdays only, no holiday calendar. Note that as a limit.

Then check the table against every tune label in `data/labels.csv` and list each disagreement. Known ones:

- T02 (NR) expects REG-02 inside the window. The table doesn't add it.
- T22 (CNP, tune) has temp_credit_eligible TRUE but no POL-02. T25 (CNP, original holdout) has the same gap. The NR and WA labels include POL-02 when eligible.
- ESC cases T38 and T39: check the candidate-intent rule against their expected ids.

Don't resolve these. List them for Tom.

- Commit: `Spec: add policy basis table (v2)`.

**Gate 1.** Tom decides each disagreement: change the table or relabel the tune case. Original holdout labels are not changed. A T25 mismatch goes in the README errata instead.

## Step 2. Tune relabels (only if Tom chose any)

- Edit `expected_policy_ids` on the tune rows Tom named. Set `changed` to y and write a one-line `change_reason` citing spec section 7.
- Rescore `results/tune-A` with the current scorer into `results/tune-A/report_relabeled.md`. Leave `report.md` as is.
- Commit: `Labels: align tune policy ids with the basis table`.

**Gate 2.** Show the diff and the rescored policy-id recall.

## Step 3. Fresh holdout (holdout2), before any v2 code

- Add 18 seeds to the MANIFEST in `scripts/gen_transcripts.py`, ids T41 to T58. Same generator model and call date method as v1.
- Class counts: NR 3, WA 3, UN 2, CNP 3, NAD 4, ESC 3. The counts are uneven on purpose. NAD has four rows in the basis table and UN has one, and the point of this set is to hit every row at least once.
- Required coverage, one seed minimum for each:
  - NR: open and eligible for temporary credit (under $250); open and not eligible ($250 or more); outside the 60-day window.
  - WA: open and eligible; open with the amount unknown; outside the 60-day window.
  - UN: family member used the card without permission; vulnerable caller with signs of unauthorized use.
  - CNP: inside the wait period; past the wait period; statement closed without the credit.
  - NAD: one each for DESCRIPTOR, PERMITTED_USER, DOCUMENTATION, QUALITY.
  - ESC: one each for SOP_GAP, LOW_CONFIDENCE, CUSTOMER_RISK.
  - Across the set: at least one charge that hasn't appeared on a statement yet, and at least one call near day 55 to 60.
- Write the coverage map (seed id to table row) into `data/labeling_notes.md` before generating.
- Generate the 18 transcripts. Rerun any that leak the label or say statement-date math aloud, and log it.
- Tom reads all 18 and fills in the label rows, using the basis table for expected policy ids.
- Add the 18 ids to `data/split.csv` as `holdout2`.
- Fallback: if labeling runs long, cut to 12 (2 per class) before cutting anything else. Decide before generating, not after reading transcripts, and log which rows lose coverage.
- Guards in `backend/main.py` and `scripts/run_batch.py`: holdout2 ids are refused unless `--holdout2` is passed. The original holdout guard stays. Classification, retrieval, and prompts don't change.
- Commits, one each: generator seeds, transcripts, split plus guards, labels. Tom commits the labels after the session that generated holdout2 has ended, so no tool output shows the label rows to that session.
- Tag Tom's labels commit `v1`. It is the last step 3 commit, so the tag holds the guards and the locked labels.

**Gate 3.** Show the class counts, the coverage map with every basis table row marked covered or not, and the tag. Don't run any model on holdout2.

## Step 4. Scorer additions (report only)

- Add a report-only check: "action stated as done." Flag notes that state an action as completed. Examples: "dispute opened," "escalated to supervisor," "transferred to fraud," "notice link sent," "card blocked," "no dispute is opened." Show the matched phrase per case.
- Move policy-id recall into the headline counts.
- Don't change any existing measure, so v1 and v2 numbers stay comparable.
- Score the committed `results/tune-A` and `results/holdout` outputs with the new scorer into `report_v2scorer.md` in each folder. Rescoring saved outputs is not a rerun.
- Add self-test cases for the new check.
- Commit: `Scorer: report actions stated as done; policy-id recall in headline`.

**Gate 4.** The holdout count should flag the five notes the README names (T08, T10, T30, T36, T37). If it doesn't, fix the check before going on.

## Step 5. Change 1: proposal wording (note-v2a)

- Spec section 2 next-action codes and the note prompt: write each action as a proposal. Example: `OPEN_DISPUTE: propose opening a billing-error dispute and sending the notice link.` Apply the same to every code and to the amount_disputed rule ("n/a when no billing dispute or fraud claim is proposed").
- Add one note rule: "State actions as proposals for the agent. Never say an action happened."
- Bump the note prompt version to `note-v2a`.
- Run tune, score, save to `results/tune-v2a/`.
- Commit: `Note prompt v2a: actions as proposals`, with the results.

**Gate 5.** Expected: "action stated as done" drops toward 0 on tune. Every other measure holds. If anything else drops, stop and show it.

## Step 6. Change 2: extract, then rules, then note (v2)

New pipeline: classify (unchanged), extract (model), rules (code), note (model).

- **Extract prompt** (`backend/prompts/extract.md`, version `extract-v1`): returns facts only. merchant, transaction_date, statement_date, not_yet_on_statement, amount_posted, amount_disputed, customer_contacted_merchant, written_notice_received, credit_date (CNP), statement_closed_without_credit (CNP), nad_subtype (NAD), candidate_intents (ESC). Unknown when the transcript doesn't say it. No next action, no policy ids.
- **Rules** (`backend/rules.py`): implements spec section 7 exactly. Pure functions, no model calls. Unit tests: at least one per table row and per derived field, plus the window and wait-period edges. Tests run without an API key.
- **Note prompt** (`note.md`, version `note-v2`): gets the facts, the rule outputs, and the snippet text for the rule-chosen ids only. It cites only those ids. Keeps the proposal wording from step 5.
- **Retrieval:** no longer picks the basis. Keep it only if the note needs supporting text beyond the chosen snippets. If it isn't needed, leave it out of the v2 path and say so.
- **Checks:** keep the existing payload checks. Add one that fails the case if the note cites an id the rules didn't choose.
- **Observability:** the run record keeps each call's model, latency, and usage, and adds the rule inputs and outputs per case. Report cost and latency per case against v1 (one more model call per case).
- Run tune, score, save to `results/tune-v2/`. Iterate on tune only. Each iteration that changes a prompt bumps its version and gets its own results folder.
- Commits, one each: rules plus tests, extract prompt, note-v2 prompt plus pipeline wiring, tune results.

**Gate 6.** Show tune policy-id recall, actions stated as done, every other measure, and cost and latency per case, against tune-A and tune-v2a. Apply the stop rule here.

## Step 7. Freeze, then run holdout2 once per version

- Tag the final v2 commit `v2`.
- Write down the Grounded scoring rule before any scoring: an action stated as done fails Grounded. Add it to spec section 5.
- Run v1 on holdout2 from tag `v1` once: `results/holdout2-v1/`.
- Run v2 on holdout2 from tag `v2` once: `results/holdout2-v2/`.
- Score both.
- Make a blind scoring sheet for Tom: the 36 notes, shuffled, version labels stripped, with a key file kept aside. Tom hand-scores the four rubric questions. Then join scores to versions.
- Commits: v1 holdout2 results, v2 holdout2 results, note scores.

**Gate 7.** Show the v1 vs v2 table on holdout2. Report counts, not percentages.

## Step 8. README and push

- Keep every existing section as published. Original holdout results don't change.
- Add a "v2" section:
  - What changed, in two lines.
  - Table: v1 vs v2 on holdout2. Intent, cost-weighted errors, next action, gold fields, policy-id recall, actions stated as done, the four note rubric answers, cost and latency per case.
  - Tune table: tune-A, tune-v2a, tune-v2.
  - Honest limits: 18 cases is a smoke signal. The class counts are uneven by design (row coverage), so don't compare per-class counts with the original holdout. holdout2 came from the same generator. The basis table and the labels were both written by the author, so policy-id recall now tests whether extracted facts pick the right row, not whether the table is right. Business days ignore holidays. Any label changed in step 2.
- Replace "What I'd change next" with what v2 did and what's next.
- Add the T25 POL-02 note to Errata if Gate 1 found it.
- Update CLAUDE.md "Current state."
- Commit: `README: v2 results on a fresh holdout`.

**Push gate.** Tom reviews the README diff, then merges `v2` to `main` and pushes.
