# holdout2-v1 run log

- Code: tag `v1` (58ba336), detached git worktree in a sibling folder; this repo's `.venv`.
- Preflight before the run: tune case T01 from the same worktree (not holdout2), ok.
- Run: `scripts\run_batch.py --holdout2`, once, 2026-12-03 16:12 (run folder `runs/20261203-161231`).
- Result: 18 written, 0 pipeline failures.
- Transport retries: 0. Policy: a transport error (HTTP error or timeout, no model output) may be retried once for that case only; a failure caused by model output stands.
