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

- 58 transcripts and gold labels committed. Split locked 28 tune / 12 holdout / 18 holdout2 (`data/split.csv`). Tag `v1` is on 58ba336 (Tom's holdout2 labels commit).
- Pipeline: `backend/main.py` (classify, retrieve, note + payload), prompts in `backend/prompts/`. Note prompt is `note-v2a` (Step 5: actions as proposals); classifier prompt and few-shot set unchanged.
- Batch runner: `scripts/run_batch.py` (tune by default, `--holdout` or `--holdout2`).
- Scorer: `scripts/score.py <run_folder> [--holdout | --holdout2] [--out NAME]`, with `--self-test`. Each flag loads only its own split's labels. It refuses to overwrite an existing report. Report adds policy ids found out of total expected and the "action stated as done" screen (section 13).
- Committed results: `results/tune-A/`, `results/holdout/` (each with `report_v2scorer.md`), and `results/tune-v2a/` (screen 0 of 21, was 10 of 21; every other measure unchanged; `findings.md` has the borderline lines). `runs/` is ignored.
- v2 plan: Steps 0 to 5 done. Next is Step 6 (extract, rules, note).
- Holdout notes hand-scored (`results/holdout/note_scores.md`): Complete 12/12, Correct next step 12/12, Grounded 12/12, Usable handoff 10/12.
- Review screen done: `.venv\Scripts\python.exe review\server.py`, then http://127.0.0.1:8765/. Log: `review/review_log.jsonl` (ignored).
- Honest limits are tracked in `data/labeling_notes.md`.

## Known issues

- `.gitignore` ignores `docs/` and `*.png`. Files there won't be committed.
- Empty `.env` values override defaults: python-dotenv loads `KEY=` as `""`, so `os.getenv(KEY, default)` returns `""`.
- `backend/requirements.txt` lists minimum versions. `requirements.lock.txt` pins the versions that ran (frozen on Windows / Python 3.12.10).
