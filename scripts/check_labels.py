"""Validate label rows in data/labels.csv without printing any values.

Default: the 18 holdout2 rows (T41..T58). Prints only "<id> <column>" for each error,
so it can run while holdout2 is blind (CLAUDE.md).

Checks: every id present once; required columns filled; allowed values; policy ids
are REG-01..REG-14 or POL-01..POL-06, no repeats, 1 to 5 per row (ESC max 3,
labeling_notes.md rule 10); reason code only on ESC; change_reason only when changed=y.

Usage:
  .venv\\Scripts\\python.exe scripts\\check_labels.py
  .venv\\Scripts\\python.exe scripts\\check_labels.py --ids T01 T40   (any inclusive id range)
"""
import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABELS = ROOT / "data" / "labels.csv"

INTENTS = {"NR", "WA", "UN", "CNP", "NAD", "ESC"}
REASONS = {"SOP_GAP", "LOW_CONFIDENCE", "CUSTOMER_RISK"}
ACTIONS = {"OPEN_DISPUTE", "FRAUD_TRANSFER", "CNP_WAIT", "RESOLVE_ON_CALL",
           "CLAIMS_DEFENSES", "SUPERVISOR", "CHARGEBACK_REVIEW"}
POLICY_ID = re.compile(r"^(REG-(0[1-9]|1[0-4])|POL-0[1-6])$")
AMOUNT = re.compile(r"^(\d+(\.\d{1,2})?|unknown|n/a)$")
ALLOWED = {
    "gold_within_60_days": {"TRUE", "FALSE", "unknown"},
    "gold_temp_credit_eligible": {"TRUE", "FALSE", "n/a"},
    "gold_notice_link_sent": {"TRUE", "FALSE"},
    "changed": {"y", "n"},
}


def id_range(first, last):
    a, b = int(first[1:]), int(last[1:])
    return [f"T{i:02d}" for i in range(a, b + 1)]


def check(rows, ids):
    errors = []
    counts = Counter(r["id"] for r in rows)
    by_id = {r["id"]: r for r in rows}
    for i in ids:
        if counts[i] == 0:
            errors.append((i, "id (row missing)"))
            continue
        if counts[i] > 1:
            errors.append((i, "id (duplicate row)"))
        r = by_id[i]
        intent = r["confirmed_intent"]
        if intent not in INTENTS:
            errors.append((i, "confirmed_intent"))
        reason = r["confirmed_reason_code"]
        if intent == "ESC" and reason not in REASONS:
            errors.append((i, "confirmed_reason_code"))
        if intent != "ESC" and reason:
            errors.append((i, "confirmed_reason_code"))
        if r["expected_next_action"] not in ACTIONS:
            errors.append((i, "expected_next_action"))
        pids = [p for p in r["expected_policy_ids"].split(";")]
        cap = 3 if intent == "ESC" else 5
        if (not r["expected_policy_ids"] or any(not POLICY_ID.match(p) for p in pids)
                or len(set(pids)) != len(pids) or not 1 <= len(pids) <= cap):
            errors.append((i, "expected_policy_ids"))
        if not AMOUNT.match(r["gold_amount_disputed"]):
            errors.append((i, "gold_amount_disputed"))
        for col, allowed in ALLOWED.items():
            if r[col] not in allowed:
                errors.append((i, col))
        if r["changed"] == "y" and not r["change_reason"].strip():
            errors.append((i, "change_reason"))
        if r["changed"] == "n" and r["change_reason"].strip():
            errors.append((i, "change_reason"))
    return errors


def main():
    ap = argparse.ArgumentParser(description="Validate label rows; prints ids and columns only")
    ap.add_argument("--ids", nargs=2, metavar=("FIRST", "LAST"), default=["T41", "T58"])
    args = ap.parse_args()
    with LABELS.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    ids = id_range(*args.ids)
    errors = check(rows, ids)
    for i, col in errors:
        print(f"{i} {col}")
    if errors:
        print(f"\nFAIL: {len(errors)} error(s) in {args.ids[0]}..{args.ids[1]}")
        return 1
    print(f"OK: {len(ids)} rows valid ({args.ids[0]}..{args.ids[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
