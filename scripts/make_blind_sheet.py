"""Make the blind note-scoring sheet for holdout2 (v2 plan step 7).

Reads the notes in results/holdout2-v1 and results/holdout2-v2. Cases are shuffled
with a fixed seed. Within each case the notes are shuffled and labeled A and B, with no
version shown. A case whose run failed in one version has one note, labeled A.

Writes:
  results/holdout2-notes/blind_sheet.md   the rubric, the Grounded rule, then the notes
  results/holdout2-notes/blind_scores.csv one row per note for Tom to fill in
  runs/holdout2_blind_key.csv             case_id, note, version (kept apart; runs/ is ignored)

Prints counts only, never note text. Refuses to overwrite any output.

--join, after Tom has filled in blind_scores.csv: checks every score is Y or N and every
row matches the key, copies the key to results/holdout2-notes/blind_key.csv, and writes
results/holdout2-notes/note_scores.md (v1 against v2, counts, plus one row per note).
A case with no note (pipeline failure) counts as N on all four questions, out of 18.

Usage:
  .venv\\Scripts\\python.exe scripts\\make_blind_sheet.py [--join]
"""
import csv
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED = 20261203
VERSIONS = {"v1": ROOT / "results" / "holdout2-v1", "v2": ROOT / "results" / "holdout2-v2"}
SPEC = ROOT / "spec" / "intake_spec.md"
OUT_DIR = ROOT / "results" / "holdout2-notes"
SHEET = OUT_DIR / "blind_sheet.md"
SCORES = OUT_DIR / "blind_scores.csv"
KEY = ROOT / "runs" / "holdout2_blind_key.csv"
SCORE_COLUMNS = ["case_id", "note", "complete", "correct_next_step", "grounded", "usable_handoff", "comment"]


def rubric_text():
    """Spec section 5's four questions and the holdout2 Grounded rule, word for word."""
    spec = SPEC.read_text(encoding="utf-8")
    section = re.search(r"^## 5\..*?(?=^## 6\.)", spec, re.S | re.M)[0]
    questions = re.findall(r"^\d\. \*\*.*$", section, re.M)
    rule = re.search(r"^Grounded, scoring rule for holdout2.*$", section, re.M)[0]
    if len(questions) != 4:
        sys.exit(f"expected 4 rubric questions in spec section 5, found {len(questions)}")
    return questions, rule


def load_notes():
    notes = {}  # case_id -> {version: note}
    for version, folder in VERSIONS.items():
        for path in sorted(folder.glob("T*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            notes.setdefault(data["id"], {})[version] = data["note"]
    return notes


def main():
    for out in (SHEET, SCORES, KEY):
        if out.exists():
            sys.exit(f"refusing to overwrite {out}")
    questions, rule = rubric_text()
    notes = load_notes()
    rng = random.Random(SEED)
    cases = sorted(notes)
    rng.shuffle(cases)

    sheet = ["# holdout2 blind note scoring", "",
             f"{len(cases)} cases. Each case has two notes, A and B, from different versions, in random order "
             "(a case with one note had a pipeline failure in the other version). "
             "Score each note in `blind_scores.csv`: Y or N for each question, plus an optional comment. "
             "Transcripts: `data/transcripts/<case_id>.json`.", "",
             "## Rubric (spec section 5)", "", *questions, "", rule, ""]
    score_rows, key_rows = [], []
    for case_id in cases:
        versions = sorted(notes[case_id])
        rng.shuffle(versions)
        sheet += [f"## {case_id}", ""]
        for label, version in zip("AB", versions):
            sheet += [f"### {case_id} note {label}", "", "~~~~text", notes[case_id][version].strip(), "~~~~", ""]
            score_rows.append({"case_id": case_id, "note": label})
            key_rows.append({"case_id": case_id, "note": label, "version": version})

    OUT_DIR.mkdir(exist_ok=True)
    SHEET.write_text("\n".join(sheet), encoding="utf-8")
    with SCORES.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=SCORE_COLUMNS)
        w.writeheader()
        w.writerows(score_rows)
    with KEY.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["case_id", "note", "version"])
        w.writeheader()
        w.writerows(key_rows)
    single = sum(1 for c in cases if len(notes[c]) == 1)
    print(f"seed {SEED}: {len(cases)} cases, {len(score_rows)} notes, {single} case(s) with one note")
    print(f"sheet  {SHEET.relative_to(ROOT)}\nscores {SCORES.relative_to(ROOT)}\nkey    {KEY.relative_to(ROOT)}")


QUESTIONS = [("complete", "Complete"), ("correct_next_step", "Correct next step"),
             ("grounded", "Grounded"), ("usable_handoff", "Usable handoff")]
KEY_COPY = OUT_DIR / "blind_key.csv"
JOINED = OUT_DIR / "note_scores.md"


def join():
    for out in (KEY_COPY, JOINED):
        if out.exists():
            sys.exit(f"refusing to overwrite {out}")
    with SCORES.open(encoding="utf-8-sig") as fh:
        scores = list(csv.DictReader(fh))
    with KEY.open(encoding="utf-8") as fh:
        key = list(csv.DictReader(fh))
    problems = []
    if len(scores) != len(key):
        problems.append(f"{len(scores)} score rows, {len(key)} key rows")
    for line, (s, k) in enumerate(zip(scores, key), start=2):
        if (s["case_id"], s["note"]) != (k["case_id"], k["note"]):
            problems.append(f"line {line}: {s['case_id']} {s['note']} does not match the key")
        for col, _ in QUESTIONS:
            if (s.get(col) or "").strip() not in ("Y", "N"):
                problems.append(f"line {line}: {s['case_id']} {s['note']} {col}={s.get(col)!r}")
    if problems:
        sys.exit("scores not joined:\n" + "\n".join(problems))

    all_cases = sorted({k["case_id"] for k in key})
    joined = [{**s, "version": k["version"]} for s, k in zip(scores, key)]
    lines = ["# holdout2 note scores (hand-scored, blind)", "",
             f"Scored by Tom against spec section 5 and its holdout2 Grounded rule, from "
             f"`blind_sheet.md` (seed {SEED}), then joined to `blind_key.csv`. "
             f"Out of {len(all_cases)} cases; a case with no note (pipeline failure) counts as N.", "",
             "| Question | v1 | v2 |", "|---|---|---|"]
    for col, name in QUESTIONS:
        cells = [f"{sum(r[col].strip() == 'Y' for r in joined if r['version'] == v)} of {len(all_cases)}"
                 for v in VERSIONS]
        lines.append(f"| {name} | {cells[0]} | {cells[1]} |")
    for v in VERSIONS:
        missing = sorted(set(all_cases) - {r["case_id"] for r in joined if r["version"] == v})
        lines.append("")
        lines.append(f"{v} notes: {len(all_cases) - len(missing)}"
                     + (f" (no note: {', '.join(missing)})" if missing else ""))
    lines += ["", "## Per note", "",
              "| case | note | version | " + " | ".join(n for _, n in QUESTIONS) + " | comment |",
              "|---|---|---|" + "---|" * len(QUESTIONS) + "---|"]
    for r in sorted(joined, key=lambda r: (r["case_id"], r["version"])):
        comment = (r.get("comment") or "").replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {r['case_id']} | {r['note']} | {r['version']} | "
                     + " | ".join(r[c].strip() for c, _ in QUESTIONS) + f" | {comment} |")
    KEY_COPY.write_bytes(KEY.read_bytes())
    JOINED.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"joined {len(joined)} notes -> {JOINED.relative_to(ROOT)}; key copied to {KEY_COPY.relative_to(ROOT)}")


if __name__ == "__main__":
    join() if "--join" in sys.argv[1:] else main()
