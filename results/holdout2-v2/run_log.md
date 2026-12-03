# holdout2-v2 run log

- Code: tag `v2` (448f14a), this working tree, verified HEAD == tag and clean before the run.
- Run: `scripts\run_batch.py --holdout2`, once, 2026-12-03 16:15 (run folder `runs/20261203-161536`).
  A launch attempt just before it failed in the launcher (interpreter path not found) before any pipeline process started; no run folder or model call resulted.
- Result: 17 written, 1 pipeline failure (T46: bad JSON from model, model output; stands, see `_failures.json`).
- Transport retries: 0. Policy: a transport error (HTTP error or timeout, no model output) may be retried once for that case only; a failure caused by model output stands.
