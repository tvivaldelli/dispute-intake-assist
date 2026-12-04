# Dispute Intake Assist

Two-day prototype. Spec: `spec/intake_spec.md`. LLM: OpenRouter only, model `anthropic/claude-haiku-5.5`.
Retrieval: keyword matching over the policy snippets, on purpose (no embeddings).
Run Python through `.venv\Scripts\python.exe`. Smoke test: `scripts/smoke_test.py`.

## How we work

- Show a plan before running anything.
- One logical change per commit.
- Run `git status` and `git log --oneline -3` before describing repo state. Never describe it from memory.
- Don't modify files outside the stated scope.
- Don't paste or print API keys.
- Stop at each gate and wait for approval.

## Rules from here on

v2 plan: `spec/v2_plan.md`.

- v1 is frozen. Tag it `v1` once holdout2 is locked (Tom's labels commit, the last step 3 commit) and never change that code. v1 prompts were frozen in the private working repo, commit 9f64749 (prompts frozen, 2026-10-28 17:28:10 -0500).
- v2 work happens on branch `v2`.
- v2 doesn't change the classifier prompt or few-shot set.
- The original holdout is never rerun. It was run once: private working repo, commit 21c7a93 (holdout run, 2026-10-28 17:30:07 -0500). Its results and labels stay exactly as published.
- A new holdout (`holdout2`) is generated, labeled, and locked before any v2 code is written.
- Nobody reads holdout2 model outputs until v2 is frozen. Then v1 runs on it once and v2 runs on it once, back to back.
- All v2 iteration happens on tune only.
- Committed reports are never overwritten. New scoring writes new files.
- From the holdout2 seeds commit until v2 is tagged, no session opens `data/transcripts/T41.json` to `T58.json`, their rows in `data/labels.csv`, their MANIFEST entries in `scripts/gen_transcripts.py`, or `data/holdout2_coverage.md`. Leak checks print flagged lines only. Diffs and file reads that would show these rows are filtered out.
- Steps 4 onward run in a fresh session. The session that ran steps 0 to 3 wrote the holdout2 seeds and saw three flagged leak-check lines; it writes no v2 prompts or scorer code.

"Action stated as done" screen (`scripts/score.py`, `DONE_PHRASES`):
- The phrase list and its two skips ("whether" in the clause, modal "to/should/will... be" before the match) were frozen at Gate 4. If a later step needs a change, stop and tell Tom, then rescore every run with the new list into new files.
- The screen is report-only. The Step 7 hand score decides Grounded.
- At each gate, read the tune notes yourself and list any action stated as done that the screen missed.

Step 6 rules tests decided at earlier gates (in addition to one per table row and derived field): CNP open, eligible, credit statement 55 to 60 days before the call (5 ids); CNP outside the window (CHARGEBACK_REVIEW); CNP with only an earlier statement more than 60 days before the call (within_60_days unknown, never false).

## Current state

- 58 transcripts and gold labels committed. Split locked 28 tune / 12 holdout / 18 holdout2 (`data/split.csv`). Tag `v1` is on 58ba336 (Tom's holdout2 labels commit). Tag `v2` is on 448f14a (the holdout2 Grounded rule commit). The `v2` branch was merged into `main`, pushed, and deleted; all work is on `main`.
- Pipeline (v2): `backend/main.py` runs classify, extract, rules, then note. The payload is built in code. Prompts are in `backend/prompts/`: classify-v1 and fewshot-v1 (unchanged from v1), extract-v1, and note-v2.
  - The extract output is validated. An invalid output is retried once with the error appended, and a second invalid output is a pipeline failure.
  - `backend/rules.py` applies spec section 7 with no model calls. It returns next_action, policy_ids, a one-line basis reason per id, the derived fields, a trace, and flags.
  - The note call gets the decision without basis reasons. The basis stays in the result JSON under `rules.outputs.basis`.
  - `retrieve()` is not on the v2 path.
- Tests: `.venv\Scripts\python.exe -m unittest discover -s tests` (rules table and derived fields, extract retry with the model stubbed). pytest is not installed.
- Batch runner: `scripts/run_batch.py` (tune by default, `--holdout` or `--holdout2`).
- Scorer: `scripts/score.py <run_folder> [--holdout | --holdout2] [--out NAME]`, with `--self-test`. Each flag loads only its own split's labels. It refuses to overwrite an existing report. Report adds policy ids found out of total expected and the "action stated as done" screen (section 13).
- Committed results (each tune run has a `findings.md` from Gate 5 on). `runs/` is ignored.
  - `results/tune-A/` and `results/holdout/` are v1, each with `report_v2scorer.md`.
  - `results/tune-v2a/`: screen 0 of 21, down from 10 of 21. Every other measure unchanged.
  - `results/tune-v2/` (note-v2): policy ids 20 of 20 cases and 45 of 45 ids, up from 6 of 20 and 30 of 45.
  - `results/tune-v2b/` and `results/tune-v2c/`: note iterations that explained the basis from rule reasons.
  - `results/tune-v2-final/`: confirmation of the shipped pipeline.
  - `results/holdout2-v1/` and `results/holdout2-v2/`: each version run once on holdout2 (2026-12-03), scored with `--holdout2`. Each has a `run_log.md`. v1 0 failures, v2 1 (T46, note call returned invalid JSON). No transport retries.
  - `results/holdout2-notes/`: blind sheet, Tom's blind scores, key, joined `note_scores.md`, `note_scores_rule_applied.md` (corrected after unblinding, not blind), and `findings.md`. `scripts/make_blind_sheet.py` makes the sheet and, with `--join`, joins scores to the key.
- Step 6 decision: **note-v2 ships.**
  - note-v2c fixed the basis problems: T33 and T35 no longer argue with REG-08, T02 states the REG-02 deadline, and no note computes dates.
  - It failed Tom's pre-set bar on length: 10 of 21 notes were over 120 words, against a limit of 6.
  - The rule was then: ship note-v2 with the rules changes and the extract retry, put the basis fixes in findings as next steps, and no v2d.
- Confirmation (`results/tune-v2-final/`):
  - Decision measures and pipeline failures match tune-v2.
  - The screen read 2 of 21 (T19, T38: "No notice link has been sent"), against 0 in tune-v2. Both are real hits under the Gate 4 definition: negated forms count, as v1's T08 and T30 do.
  - The note inputs for T19 and T38 were byte-identical across the two runs, so note wording varies from run to run. This is recorded in the honest limits.
- v2 plan: Steps 0 to 7 done. v2 is tagged, so the holdout2 blind rule has ended.
- holdout2 (counts out of 18, v2's T46 failure counted as a miss): next action v1 15, v2 14 (14 against 14 on the 17 both finished); policy ids all present v1 1, v2 15; screen v1 9 of 18, v2 1 of 17. Hand Grounded blind v1 17, v2 16; rule applied v1 8, v2 17.
- Step 8 done: README v2 section committed, and `v2` merged into `main` and pushed by Tom.
- Holdout notes hand-scored (`results/holdout/note_scores.md`): Complete 12/12, Correct next step 12/12, Grounded 12/12, Usable handoff 10/12.
- Review screen done: `.venv\Scripts\python.exe review\server.py`, then http://127.0.0.1:8765/. Log: `review/review_log.jsonl` (ignored).
- Honest limits are tracked in `data/labeling_notes.md`.

## Known issues

- `.gitignore` ignores `docs/` and `*.png`. Files there won't be committed.
- Empty `.env` values override defaults: python-dotenv loads `KEY=` as `""`, so `os.getenv(KEY, default)` returns `""`.
- `backend/requirements.txt` lists minimum versions. `requirements.lock.txt` pins the versions that ran (frozen on Windows / Python 3.12.10).
