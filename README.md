# Dispute Intake Assist

**Synthetic data. Prototype, not production.** The transcripts are generated, and the issuer policy snippets (POL-\*) are invented for this project. The regulation snippets (REG-\*) paraphrase public Reg Z, 12 CFR 1026.12 and 1026.13. See [Errata](#errata).

## Summary

A prototype that reads a card-dispute call, proposes the next step and the rule behind it, and leaves the decision to a human. All calls are synthetic.

**Round 1 (v1).** The model made the right call and often cited the wrong rule. On 12 held-out calls, every next step was right, and 2 of 12 notes cited every rule that applied.

**Round 2 (v2).** I moved the policy out of the model. The model now extracts facts from the call, and a rules table I wrote picks the next step and the rule. To test it, I wrote 18 new calls, labeled them, and locked them before building v2. Each version ran on them once.

| On the 18 new calls | v1 | v2 |
|---|---|---|
| Notes citing every rule that applied | 1 | 15 |
| Notes stating a proposed action as already done | 9 of 18 | 1 of 17 |
| Next step correct | 15 | 14 |
| Calls the pipeline failed on | 0 | 1 |

**What v2 fixed.** The reason behind each decision, and notes that claimed work was done when it was only proposed.

**What v2 did not fix.** The decisions themselves. On the 17 calls both versions finished, each got 14 next steps right. v2 got one refund call wrong because the model misread a date, and it failed on one call when the model returned malformed output. It costs about a sixth more per call and runs about two seconds slower.

**How I kept it honest.** Errors were priced before tuning. The test set was locked before the build, and each version ran once. I scored the notes without knowing which version wrote them. My own scoring drifted from my written rule, and an automated check caught it. Every label I corrected is listed.

Details: [v2 results](#v2-extract-facts-rules-decide-2026-12-04), [limits](#limits), [what I'd change next](#what-id-change-next). The code on main is v2, and v1 is at tag v1. The v1 sections below are as published, except "What I'd change next", which v2 replaced, and one added erratum.

## The problem

When a cardholder calls about a charge, the intake agent has to decide what kind of problem it is. That decision sets what happens next: a billing-error dispute under Reg Z, a fraud claim and a card block, or no dispute at all.

The mistakes don't cost the same. Missing fraud lets more charges land. Telling a customer with a real billing error that it isn't one strips a legal protection. Opening a dispute on a valid charge can trigger temporary credit the issuer shouldn't give. Mixing up two dispute types is mostly rework.

This prototype tests whether a model can do first-pass intake and propose the next step with its policy basis, leaving the decision to a human. The eval is built around those unequal costs.

## What it does

It reads a card billing-dispute call transcript and classifies the intent (not received, wrong amount, unauthorized, credit not posted, not a dispute, or escalate). It then retrieves the relevant policy snippets and drafts an after-call note and a structured payload of proposed next steps. **The model proposes and never acts.** A human approves or overrides every proposal in the review screen.

Three-minute walkthrough: https://www.loom.com/share/930fb9049c5d42b48cefb96bc4033aa6

## How it works

```mermaid
flowchart LR
  T["Call transcript"] --> C["Classify intent<br/>(Claude Haiku 5.5)"]
  C --> R["Retrieve policy snippets<br/>(keyword match)"]
  R --> N["Draft note + payload"]
  N --> H["Review screen<br/>human approves or overrides"]
  N --> S["Scorer<br/>cost grid + note rubric"]
```

All model calls go through OpenRouter. Nothing in the pipeline takes an action. The review screen is where a proposal becomes a decision.

## Key decisions

- **The model proposes, a human decides.** Every next step is a proposal in the review screen. The expensive mistakes, missed fraud and credit on a valid charge, are the ones a human should catch before they happen.
- **Errors were priced before tuning.** The cost grid went into the spec before any prompt. The targets are the expensive cells: recall on unauthorized charges, and recall on "is this a dispute at all." The spec deprioritizes mixups among dispute types because they're cheap.
- **The split was locked first, and the holdout ran once.** Prompts were frozen before the holdout ran, and nothing changed after. A rerun is a new experiment. Timestamps are in Eval design.
- **Unknowns stay unknown.** Any payload field the transcript doesn't support is marked `unknown`, never inferred. One invented fact fails a note.
- **Code wins where it has the answer.** Intent and escalate reason always match the classifier, and the payload can't cite a policy id that retrieval didn't return. Everything else that's checked, like a next action that doesn't fit the intent or a 60-day flag that disagrees with the dates, gets flagged for the reviewer, not fixed. If the classifier's output can't be used at all, the case fails and never reaches the reviewer.
- **Keyword retrieval, not embeddings.** Simplest retrieval first. The eval showed it's the weak spot.
- **One small model.** Claude Haiku 5.5 both classifies and writes notes. Start with the cheapest model and move up only if the eval says so. At $0.0018 a case, cost isn't the constraint. Retrieval is.
- **Synthetic data only.** No real calls or customer data. A different model family generated the transcripts than the one that classifies them.
- **One intent per call.** Calls with two issues escalate, or the agent picks the primary issue and flags the second. This keeps labels clean at 40 cases.

## Eval design

- **Models.** Classifier and note generator: `anthropic/claude-haiku-5.5`. Transcript generator: `google/gemini-3.8-flash`. Both through OpenRouter.
- **40 labeled transcripts.** Split 28 tune / 12 holdout, stratified 2 per class in the holdout, and locked in [`data/split.csv`](data/split.csv) before the prompts were first committed. Labeling rules and honest limits are in [`data/labeling_notes.md`](data/labeling_notes.md). The full spec is in [`spec/intake_spec.md`](spec/intake_spec.md).
- **Order of events** (from the private working repo this was published from, 2026-10-28, -0500):
  - split locked: commit a5cbc78, 16:20:46
  - prompts first committed: commit 2cde1cf, 17:07:15 (unchanged after this)
  - prompts frozen: commit 9f64749, 17:28:10 (adds the scorer only; marks the freeze, no prompt change)
  - holdout run: commit 21c7a93, 17:30:07 (adds report-only policy-id recall to the scorer); run folder `20261028-173014` (17:30:14)
  - The holdout ran once and nothing was changed after seeing it.
- **Cost-weighted error grid** (spec section 4). Errors are priced by who gets hurt, not counted equally.
  - *UNAUTHORIZED row, all customer harm:* missed fraud lets more charges land, so UN is tuned for recall. Over-routing a real purchase to fraud costs only a card reissue.
  - *NOT A DISPUTE column, all customer harm:* telling a customer with a real billing error that it isn't one strips a legal protection. It's the worst common mistake.
  - The idea of pricing each error by who gets hurt comes from Steve Yegge's essay "The Counting House" (https://yegge.ai/essays/the-counting-house/). The grid applies it to Reg Z card disputes.
- **Grounding check.** Every fact in the note and payload must appear in the transcript. A single invented fact fails the note outright, whatever else it gets right.
- **Note scoring.** Notes are hand-scored by the author (12). An LLM judge was planned and not built.

## Results (holdout)

**12 cases is a smoke signal, not a benchmark.** Two cases per class can't separate a good classifier from a lucky one. The holdout is there to catch overfitting to the 28 tune cases, not to make a performance claim.

| Measure | Holdout |
|---|---|
| Intent correct, by class (NR, WA, UN, CNP, NAD, ESC) | [2 of 2 each](results/holdout/report.md#3-per-class) |
| UN caught | [2 of 2](results/holdout/report.md#4-8-headline-counts) |
| Disputes caught (not predicted NAD) | [8 of 8](results/holdout/report.md#4-8-headline-counts) |
| Temp-credit precision | [3 of 3 predicted true](results/holdout/report.md#4-8-headline-counts) |
| Escalations on clear cases | [0 (2 predicted ESC)](results/holdout/report.md#4-8-headline-counts) |
| Next action | [12 of 12](results/holdout/report.md#4-8-headline-counts) |
| Gold fields: amount_disputed, within_60_days, temp_credit_eligible, notice_link_sent | [12 of 12 each](results/holdout/report.md#9-gold-fields) |
| Cost-weighted errors | [$0](results/holdout/report.md#2-cost-weighted-errors-illustrative-c5-h50-x500) |
| **Policy-id recall, all expected ids present** | [**2 of 12**](results/holdout/report.md#12-policy-id-recall-report-only) |
| Cost / latency | [$0.0018 / 9.4 s per case](results/holdout/report.md#11-cost-and-latency) |

| Note rubric (hand-scored) | Yes |
|---|---|
| Complete | [12/12](results/holdout/note_scores.md) |
| Correct next step | [12/12](results/holdout/note_scores.md) |
| Grounded | [12/12 as scored](results/holdout/note_scores.md); 7/12 read literally (see below) |
| Usable handoff | [10/12](results/holdout/note_scores.md#usable-handoff-n) (T30, T37) |

- **Tune vs. holdout.** Tune run A ([report](results/tune-A/report.md)) scored the same as the holdout on its 21 clean cases: intent 21 of 21, UN 4 of 4, disputes 16 of 16. Next action and gold fields were 20 of 20 (T38 is scored on intent only). That means no sign of overfitting. It also means both sets are at the ceiling, and they can't show a gap even if one exists.
- **Few-shot.** 7 tune cases are few-shot examples in the classifier prompt (T03, T14, T17, T22, T29, T39, T40). They're excluded from tune scoring. None is in the holdout.
- **Blind relabel.** The author blind-relabeled 8 holdout cases (IDs not recorded): 6 matched, and T15 and T37 disagreed. Both disagreements sit on the UN boundary and were resolved in favor of the drafted label, per the spec.
- **Grounded, read literally.** Five notes state a proposed action, or a decision not to act, as done: T10 ("dispute opened"), T36 and T37 ("Escalated to supervisor"), T08 ("No dispute is opened and no notice link is sent"), and T30 ("No billing dispute opened"). The author scored them as grounded, treating the action as the model's proposal rather than a fact about the call, but that rule wasn't written down before scoring. Read literally, the Grounded rule fails all five, which gives 7 of 12 (note text only; the payload is covered below). Most of the past tense comes from the spec's own wording, which the note prompt copies: the action definition "OPEN_DISPUTE: billing-error dispute opened, notice link sent" and the amount rule "n/a when no billing dispute or fraud claim is opened". "Escalated to supervisor" (T36, T37) has no source in the prompt. The same wording sets notice_link_sent to true on all five OPEN_DISPUTE payloads. The review screen shows a stale-note banner after an override.
- **The weak spot is retrieval, not classification.** The right decisions often cite the wrong basis. [`findings.md`](results/holdout/findings.md) lists the post-run review: wrong or missing citations on T08, T30 and T37, and notes that describe proposed actions as done.

## v2: extract facts, rules decide (2026-12-04)

### What changed

Notes state every action as a proposal, never as done. The model extracts facts, and code ([`backend/rules.py`](backend/rules.py), spec section 7) picks the next action, policy ids and derived fields; the note cites only those ids.

```mermaid
flowchart LR
  T["Call transcript"] --> C["Classify intent<br/>(model)"]
  C --> E["Extract facts<br/>(model, validated, one retry)"]
  E --> R["Rules pick next action,<br/>policy ids, derived fields<br/>(code, spec section 7)"]
  R --> N["Draft note<br/>(model, cites only rule-chosen ids)"]
  R --> P["Build payload<br/>(code)"]
  N --> H["Review screen<br/>human approves or overrides"]
  P --> H
```

### Protocol

- **A new holdout, locked first.** holdout2 is 18 new transcripts (T41 to T58), from the same generator and call date, seeded to cover the rows of the policy basis table. Two CNP rows have no seed (outside the window; open and eligible at day 55 to 60) and are covered by unit tests instead ([coverage map](data/holdout2_coverage.md)). It was generated, labeled by the author, and locked under tag `v1` before any v2 code was written. Four rows were corrected before any holdout2 run, after v2 was built on tune (see Limits).
- **Tune only.** All v2 iteration ran on the 28 tune cases.
- **Grounded rule written first.** The holdout2 Grounded rule went into spec section 5 before any holdout2 note was read. Tag `v2` is on that commit.
- **One run each.** v1 ran once from tag `v1`, then v2 ran once from tag `v2`, back to back on 2026-12-03. A transport error could be retried once per case. None happened.
- **Notes scored blind.** The author scored the notes from a sheet with cases shuffled (fixed seed), each case's two notes labeled A and B in random order, and the version key kept apart. Scores were then joined to the key.

### Results (holdout2)

**18 cases is a smoke signal, not a benchmark.** Class counts are uneven by design (NR 3, WA 3, UN 2, CNP 3, NAD 4, ESC 3), so don't compare per-class counts with the original holdout. v2 failed on T46, which counts as a miss in v2's column.

| Measure | v1 | v2 |
|---|---|---|
| Pipeline failures | [0](results/holdout2-v1/report.md#4-8-headline-counts) | [1 (T46)](results/holdout2-v2/report.md#4-8-headline-counts) |
| Intent correct | [16 of 18](results/holdout2-v1/report.md#3-per-class) | [15 of 18](results/holdout2-v2/report.md#3-per-class) |
| UN caught | 2 of 2 | 2 of 2 |
| Disputes caught (not predicted NAD) | 11 of 11 | 10 of 11 |
| Escalations on clear cases | 1 (3 predicted ESC) | 1 (3 predicted ESC) |
| Next action | 15 of 18 | 14 of 18 |
| amount_disputed | [14 of 18](results/holdout2-v1/report.md#9-gold-fields) | [14 of 18](results/holdout2-v2/report.md#9-gold-fields) |
| within_60_days | 18 of 18 | 17 of 18 |
| temp_credit_eligible | 15 of 18 | 14 of 18 |
| notice_link_sent | 15 of 18 | 14 of 18 |
| Temp-credit precision | 3 of 4 predicted true | 3 of 5 predicted true |
| Cost-weighted errors | $0 (both intent misses involve ESC, outside the grid) | $0 (both intent misses involve ESC, outside the grid) |
| **Policy ids, all expected present** | [**1 of 18**](results/holdout2-v1/report.md#12-policy-id-recall-report-only) | [**15 of 18**](results/holdout2-v2/report.md#12-policy-id-recall-report-only) |
| Policy ids, expected ids found | 18 of 38 | 34 of 38 |
| Action stated as done (screen) | [9 of 18 notes](results/holdout2-v1/report.md#13-action-stated-as-done-screen-report-only-the-hand-score-decides-grounded) | [1 of 17 notes](results/holdout2-v2/report.md#13-action-stated-as-done-screen-report-only-the-hand-score-decides-grounded) |
| Cost / latency per case | $0.0018 / 9.4 s | $0.0021 / 11.3 s |

Both versions miss intent on the same two cases: T45 (gold WA, both escalated) and T57 (gold ESC, both said NR). Per-case detail and findings: [`results/holdout2-notes/findings.md`](results/holdout2-notes/findings.md).

### What v2 did not improve

- **Decisions tie.** On the 17 cases both versions finished, next action is 14 against 14 and intent is 15 against 15. v2 fixed the basis, not the decision.
- **Refund calls, opposite misses.** v2 opened a dispute on T49 (gold CNP_WAIT). The extractor counted a statement that closed before the refund as closed without the credit. v1 proposed CNP_WAIT on T51 (gold OPEN_DISPUTE), though a statement had closed without the credit. T49 is one of the four rows corrected before any holdout2 run. Under its original label (OPEN_DISPUTE), v2 would have matched and v1 missed. The labeling form's question was unclear in the same way the extractor's reading was.
- **A new failure point.** v2's note call returned invalid JSON on T46. Only the extract call validates and retries, so the case failed. v1 produced a note for T46.
- **Cost and latency.** One more model call per case: $0.0018 to $0.0021 and 9.4 s to 11.3 s per case.

### Tune runs

21 clean tune cases (7 few-shot excluded). Next action and policy ids are on 20 (T38 is scored on intent only); the screen is on 21 notes.

| Run | Change | Next action | All expected ids | Ids found | Screen | Failures | Cost / latency per case |
|---|---|---|---|---|---|---|---|
| [tune-A](results/tune-A/report_v2scorer.md) | v1 | 20 of 20 | 6 of 20 | 30 of 45 | 10 of 21 | 0 | $0.0017 / 8.9 s |
| [tune-v2a](results/tune-v2a/report.md) | actions as proposals (note-v2a) | 20 of 20 | 6 of 20 | 30 of 45 | 0 of 21 | 0 | $0.0018 / 8.9 s |
| [tune-v2](results/tune-v2/report.md) | extract, rules, note-v2 | 20 of 20 | 20 of 20 | 45 of 45 | 0 of 21 | 0 | $0.0020 / 11.3 s |
| [tune-v2b](results/tune-v2b/report.md) | note explains each id from rule reasons | 20 of 20 | 20 of 20 | 45 of 45 | 0 of 21 | 1 (T39) | $0.0021 / 11.0 s |
| [tune-v2c](results/tune-v2c/report.md) | short basis clauses | 20 of 20 | 20 of 20 | 45 of 45 | 0 of 21 | 0 | $0.0021 / 11.4 s |
| [tune-v2-final](results/tune-v2-final/report.md) | shipped pipeline (note-v2), confirmation | 20 of 20 | 20 of 20 | 45 of 45 | 2 of 21 | 0 | $0.0020 / 10.4 s |

- **v2c fixed the basis wording and failed the length bar.** The bar was set before the run: 6 or fewer notes over 120 words. v2c had 10 (tune-v2 had 5, v2b had 14). By the bar, note-v2 shipped and the basis-reason fix moved to next steps ([findings](results/tune-v2c/findings.md)).
- **The screen varies across identical runs.** It read 0 of 21 in tune-v2 and 2 of 21 in tune-v2-final. The note inputs for the two flagged cases (T19, T38) were byte-identical across runs, so note wording varies from run to run.

### Note scores (hand-scored, holdout2)

| Question | v1 blind | v1 rule applied | v2 blind | v2 rule applied |
|---|---|---|---|---|
| Complete | 18 of 18 | 18 of 18 | 17 of 18 | 17 of 18 |
| Correct next step | 16 of 18 | 15 of 18 | 15 of 18 | 14 of 18 |
| Grounded | 17 of 18 | **8 of 18** | 16 of 18 | **17 of 18** |
| Usable handoff | 18 of 18 | 18 of 18 | 17 of 18 | 17 of 18 |

- **Grader drift.** The author's blind Grounded scores passed 9 v1 notes that the written rule fails: "No dispute was opened", "no billing dispute is opened", "Escalated to supervisor". The rule names these forms as fails. The screen flagged 8 of the 9. It's the same pattern as the original holdout, where five notes pass as scored and fail read literally.
- **Rule applied, corrected after unblinding.** These scores are not blind. The [blind scores](results/holdout2-notes/note_scores.md) stand unchanged. [The rule-applied table](results/holdout2-notes/note_scores_rule_applied.md) lists all 12 changed cells and the reason for each. Two v2 sentences are borderline and left as scored (T45, T48). If both count as fails, v2 Grounded is 15 of 18.

### Limits

From [`data/labeling_notes.md`](data/labeling_notes.md):

- Synthetic transcripts, one generator model. No human baseline.
- One intent per call. A real system would split T38 into two disputes.
- CUSTOMER_RISK has no clean case in the original 40. The one generated became a fraud case under the precedence rule. holdout2 has one (T58).
- The generator leaked day counts in 10 of the original cases. They were caught before labeling and regenerated.
- T38 is excluded from gold-field scoring: one row can't hold three accepted answers.
- v1 labels: intent for T01 to T10 by the author; the rest and all gold fields drafted by Claude (same family as the classifier, had seen the scenario seeds), then reviewed and corrected by the author.
- Original holdout blind relabel: 6 of 8 intents matched. Both disagreements (T15, T37) sit on the UN boundary.
- Two tune runs with the same v1 prompts: 0 of 28 intent or next-action changes. Note wording varied.
- The original holdout ran once, with prompts frozen before it.
- escalate_reason is not scored. Pronoun flags aren't checked for who they refer to.
- The holdout2 seeds were written by the same assistant that wrote the v2 prompts. It didn't read the holdout2 transcripts or labels before v2 was tagged.
- The author made every holdout2 judgment call from the transcripts. A form built by an assistant outside the build session applied spec section 7 to fill the derived fields. No model drafted a holdout2 label.
- On first pass, the author's intent differed from the seed on 2 of 18 holdout2 calls, and the seed label was kept on both. The recorded one is **T57** (first pass NR). The other id wasn't recorded.
- Note wording varies between runs on identical inputs (the screen read 0 and 2 of 21 on two runs of the shipped pipeline). Each version ran once on holdout2.

Added for v2:

- **18 cases**, class counts uneven by design. holdout2 came from the same generator as the original 40.
- **4 holdout2 label rows were corrected before any holdout2 run, after v2 was built on tune**, following a consistency review by an assistant outside the build session: **T45** and **T47** within_60_days TRUE to unknown, **T58** unknown to TRUE, and **T49** OPEN_DISPUTE to CNP_WAIT. The T49 correction decides one next-action miss in each version (see above).
- **T57's label is in doubt.** The author's first pass was NR, and scoring blind, the author accepted OPEN_DISPUTE in both notes. The label stays ESC. Both versions are affected equally.
- **Two kinds of correction after unblinding**, both in the rule-applied table only: the written Grounded rule applied to both versions, and judgment changes (T57 Correct next step to N for both versions, T53 v2 Grounded to Y).
- **Blinding was partial.** Notes were paired by case, and style gives the version away: v2 writes "Proposed:" and cites rule-chosen ids. T46 had one note, which was v1 by elimination.
- **The author wrote both the basis table and the labels**, so policy-id recall tests whether the extracted facts pick the right row, not whether the table is right.
- **Credit card disputes only.** The policy is Reg Z. Debit card disputes fall under Reg E, and the policy basis table is what would change.
- **amount_disputed on CHARGEBACK_REVIEW** carries the disputed amount, following the T08 precedent, though labeling rule 6 says n/a when no dispute is opened. v1's T43 miss is this field.
- **Business days ignore holidays** in the CNP wait.
- **Two tune labels changed at Gate 2:** T22 gained POL-02 and T39 dropped POL-03 (spec section 7). Both are few-shot cases, excluded from scoring. See Errata for T25.
- **The rules and the labels share one reading of section 7.** Before the holdout2 run, `rules.py` was cross-checked against the labeling form's logic on 14 synthetic cases. One rule changed to match the Gate 1 definition: a QUALITY candidate adds REG-13 only.
- **The review screen is unchanged from v1.** It shows v2's proposal, note, policy ids and payload. It does not show the extracted facts or the rule reasons, and its header still says 'Model proposal' although code picks the next action in v2.

## What I'd change next

- **Validate and retry every model call**, not only extract. The note call caused v2's one failure (T46).
- **Extract dates and let code compare them.** The extractor returns the statement date and the credit date, and code decides whether a statement closed without the credit (T49).
- **Pass each rule's reason to the note within a length budget.** v2c showed reasons fix the basis wording (T33, T35, T02). It failed the 120-word bar, and T53 showed a correct id reads as wrong without one.
- **Add negation and "escalated as" forms to the screen**, such as "No dispute is open" (T51) and "Escalated as ESC" (T45). The phrase list is frozen, so this means rescoring every run into new files.
- **A harder set.** The cost grid priced $0 on holdout2 though both versions missed intent twice, because ESC sits outside the grid. The next set needs adversarial UN and NAD boundary cases, enough of them that a miss shows, and a price for a wrong or missed escalation.

## Errata

All 14 REG snippets were checked against the eCFR text (as of 2026-11-05). The four below needed correction; the other ten matched. The corpus is published as it ran, and the corrections haven't been evaluated. Sources: [§ 1026.13](https://www.ecfr.gov/current/title-12/part-1026/section-1026.13) and [Supplement I to Part 1026](https://www.ecfr.gov/current/title-12/part-1026/appendix-Supplement%20I%20to%20Part%201026) (official commentary).

- **REG-01 vs REG-11 (contradiction).** REG-01 lists "a request for clarification or documentation" as a billing error, and REG-11 says a bare receipt request is not one. Under § 1026.13(a)(6), documentation counts only as part of a clarification request, and comment 13(a)(6)-1 excludes documentation requests made on their own. In the committed runs REG-11 was never retrieved, and T32 (a receipt request) cited REG-01.
- **REG-09 (overstated).** It says the cardholder never has to contact the merchant first. Comment 13(a)(3)-3 says that only for not-delivered or not-accepted claims under § 1026.13(a)(3).
- **REG-03 (unsourced sentence).** "A phone call alone does not trigger the statutory process" isn't in § 1026.13. It follows from the written-notice rule in § 1026.13(b), and the explicit source is comment 7(a)(9)-2.
- **REG-14 (partly sourced).** Its first two sentences match comment 13(c)-1, which is permissive ("may"). The third, "doesn't mean the issuer agrees an error occurred", comes from comment 13(c)-2, which covers correction without investigation. Giving temporary credit at phone intake is issuer practice (POL-02), not Reg Z.

One label erratum, found when the v2 policy basis table was checked against the labels:

- **T25 (original holdout, CNP): POL-02 missing.** Its temp_credit_eligible is TRUE, but its expected policy ids leave out POL-02. NR and WA labels include POL-02 when eligible, and the tune case with the same gap (T22) was relabeled at Gate 2. Original holdout labels don't change, so T25 stays scored as published.

## How to run

Requires Python 3.12. Tested on Windows. On macOS or Linux, use `.venv/bin/python`.

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
.venv\Scripts\python.exe scripts\score.py --self-test   # no key needed
.venv\Scripts\python.exe -m unittest discover -s tests  # rules table and extract retry, no key needed
.venv\Scripts\python.exe review\server.py               # review screen over results/: http://127.0.0.1:8765/
```

A full run makes model calls and needs **your own OpenRouter API key**:

1. Copy `.env.example` to `.env` and uncomment `OPENROUTER_API_KEY=` with your key. Leave unused lines commented out: an empty `KEY=` overrides the defaults.
2. `.venv\Scripts\python.exe scripts\smoke_test.py` checks the key.
3. `.venv\Scripts\python.exe scripts\run_batch.py` runs the 28 tune cases into `runs/<timestamp>/` (about $0.04 and 4 minutes with the v2 pipeline). Then score it with `scripts\score.py runs\<timestamp>`.

All model calls go through OpenRouter (`anthropic/claude-haiku-5.5` by default). `run_batch.py --holdout` and `--holdout2` exist, and `score.py` takes the matching flag. The published holdout and holdout2 results are the single runs above. A rerun is a new experiment, not a replication.

**Running each version.** main is v2. v1 is at tag `v1`. To run one version without moving your checkout, use a worktree. It needs its own `.env` and can share the `.venv`:

```
git worktree add --detach ..\dia-v1 refs/tags/v1      # or refs/tags/v2
copy .env ..\dia-v1\.env
cd ..\dia-v1
<your clone>\.venv\Scripts\python.exe scripts\run_batch.py --holdout2
```

Score the run with the scorer on main: `scripts\score.py <run_folder> --holdout2`. Tag `v1` has no unit tests, and its scorer predates the `--holdout2` flag and the "action stated as done" screen. Both published holdout2 results were scored with the current scorer.

## Known limits (v1, as published)

For v2, see [Limits](#limits) in the v2 section.

- **Small set.** 40 transcripts and 12 holdout cases, reported as counts, not percentages.
- **Synthetic transcripts** from one generator model. There's no human baseline, and real calls are messier.
- **Single model.** Classifier and note writer are the same model, and gold labels were drafted with help from a model of the same family, then reviewed by the author.
- **Keyword retrieval**, on purpose (no embeddings). It's the main suspect for the low policy-id recall above.
- One intent per call. Escalation reasons aren't scored. See [`data/labeling_notes.md`](data/labeling_notes.md) for the full list.

`CLAUDE.md` is the working agreement used with Claude Code while building this.

## License

MIT. See [LICENSE](LICENSE).
