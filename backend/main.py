"""Dispute intake pipeline (v2): classify -> extract -> rules -> note.

The classifier picks the intent. The extractor returns facts only. backend/rules.py
applies spec section 7 to choose next_action, policy_ids, and the derived fields.
Code builds the payload; the note model writes only the note. Keyword retrieval
(retrieve) is not on the v2 path: the rules choose the policy basis.

Usage:
  .venv\\Scripts\\python.exe backend\\main.py T01 T12 [--holdout | --holdout2]

Only the transcript turns and call_date are sent to a model. Every other field in
the transcript file (id, hard_case, seed_intent, seed_reason_code, ...) is stripped.
Holdout ids are refused unless --holdout is passed. holdout2 ids are refused unless
--holdout2 is passed; --holdout does not unlock them.
"""
import argparse
import csv
import json
import math
import os
import re
import sys
import time
from datetime import date, datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # also run as a script
from backend.rules import decide  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

SPEC = ROOT / "spec" / "intake_spec.md"
TRANSCRIPTS = ROOT / "data" / "transcripts"
SPLIT = ROOT / "data" / "split.csv"
PROMPTS = Path(__file__).resolve().parent / "prompts"
RUNS = ROOT / "runs"

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "anthropic/claude-haiku-5.5"
# Empty .env values load as "", so fall back with `or`, not a getenv default.
CLASSIFY_MODEL = os.getenv("OPENROUTER_MODEL") or DEFAULT_MODEL
NOTE_MODEL = os.getenv("NOTE_MODEL") or CLASSIFY_MODEL
EXTRACT_MODEL = os.getenv("EXTRACT_MODEL") or CLASSIFY_MODEL

SENT_FIELDS = {"transcript", "call_date"}
INTENTS = {"NR", "WA", "UN", "CNP", "NAD", "ESC"}
ESCALATE_REASONS = {"SOP_GAP", "LOW_CONFIDENCE", "CUSTOMER_RISK"}
NEXT_ACTIONS = {"OPEN_DISPUTE", "FRAUD_TRANSFER", "CNP_WAIT", "RESOLVE_ON_CALL",
                "CLAIMS_DEFENSES", "SUPERVISOR", "CHARGEBACK_REVIEW"}
PAYLOAD_FIELDS = ["intent", "escalate_reason", "merchant", "transaction_date", "statement_date",
                  "amount_posted", "amount_disputed", "customer_contacted_merchant", "within_60_days",
                  "notice_link_sent", "written_notice_received", "temp_credit_eligible",
                  "next_action", "policy_ids"]
# Spec section 2 next-action codes, read by intent.
ALLOWED_NEXT_ACTIONS = {
    "NR": {"OPEN_DISPUTE", "CHARGEBACK_REVIEW"},
    "WA": {"OPEN_DISPUTE", "CHARGEBACK_REVIEW"},
    "CNP": {"CNP_WAIT", "OPEN_DISPUTE", "CHARGEBACK_REVIEW"},
    "UN": {"FRAUD_TRANSFER"},
    "NAD": {"RESOLVE_ON_CALL", "CLAIMS_DEFENSES"},
    "ESC": {"SUPERVISOR"},
}
GENDERED_PRONOUN = r"\b(?:he|she|him|her|his|hers)\b"
POLICY_ID = r"(?:REG|POL)-\d{2}"
TOP_K = 3


class PipelineError(Exception):
    pass


# --- inputs ---

def load_split():
    with open(SPLIT, encoding="utf-8", newline="") as f:
        return {r["id"]: r["split"] for r in csv.DictReader(f)}


def load_case(case_id):
    """Return the model-visible case and the names of the fields stripped from it."""
    raw = json.loads((TRANSCRIPTS / f"{case_id}.json").read_text(encoding="utf-8"))
    turns = []
    # Blank lines between turns (T12, T36) are dropped; a line with no speaker
    # continues the previous turn.
    for line in raw["transcript"].splitlines():
        line = line.strip()
        if not line:
            continue
        if turns and not re.match(r"^(Agent|Customer):", line):
            turns[-1] += " " + line
        else:
            turns.append(line)
    case = {"call_date": raw["call_date"], "turns": turns}
    return case, sorted(set(raw) - SENT_FIELDS)


def case_message(case):
    return f"Call date: {case['call_date']}\n\nTranscript:\n" + "\n".join(case["turns"])


def load_prompt(name):
    """Prompt files start with a 'version: <v>' line, then a '---' line."""
    head, body = (PROMPTS / name).read_text(encoding="utf-8").split("\n---\n", 1)
    return head.removeprefix("version:").strip(), body.strip()


def load_corpus():
    """The 20 policy snippets from spec section 3."""
    corpus = {}
    for line in SPEC.read_text(encoding="utf-8").splitlines():
        m = re.match(rf"^- \*\*({POLICY_ID}) (.+?)\.\*\* (.+)$", line)
        if m:
            corpus[m[1]] = f"{m[2]}. {m[3]}"
    if len(corpus) != 20:
        raise PipelineError(f"expected 20 policy snippets in spec section 3, found {len(corpus)}")
    return corpus


def load_taxonomy():
    """Spec section 1 rows: intent -> definition plus correct next action."""
    rows = {}
    for line in SPEC.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| (NR|WA|UN|CNP|NAD|ESC) \| [^|]+ \| (.+?) \| (.+?) \|$", line)
        if m:
            rows[m[1]] = f"{m[2]} {m[3]}"
    if set(rows) != INTENTS:
        raise PipelineError(f"spec section 1 taxonomy rows found: {sorted(rows)}")
    return rows


# --- retrieval ---

STOPWORDS = set("""a an and are as at be been but by can could did do does for from had has
have he her his how i if in into is it its just me my no not of on or our she so that the
their them then there they this to was we were what when which who will with would you your
yes okay""".split())


def tokens(text):
    out = []
    for w in re.findall(r"[a-z]+", re.sub(POLICY_ID, " ", text).lower()):
        if len(w) < 3 or w in STOPWORDS:
            continue
        for suffix in ("ing", "ed", "es", "s"):
            if w.endswith(suffix) and len(w) - len(suffix) >= 4:
                w = w[: -len(suffix)]
                break
        out.append(w)
    return out


def retrieve(case, intent, corpus, taxonomy):
    """Top-k snippets by keyword overlap, weighted by IDF across the 20 snippets.

    Query: transcript turns plus the spec section 1 row for the predicted intent.
    Snippet ids that the row names (e.g. POL-04 for NR) rank first.
    """
    query = set(tokens(" ".join(case["turns"]) + " " + taxonomy[intent]))
    docs = {pid: set(tokens(text)) for pid, text in corpus.items()}
    df = {}
    for terms in docs.values():
        for t in terms:
            df[t] = df.get(t, 0) + 1
    scores = {pid: sum(math.log(1 + len(docs) / df[t]) for t in query & terms)
              for pid, terms in docs.items()}
    cited = set(re.findall(POLICY_ID, taxonomy[intent]))
    ranked = sorted(corpus, key=lambda pid: (pid not in cited, -scores[pid], pid))
    return [{"id": pid, "score": round(scores[pid], 3), "cited_by_intent": pid in cited,
             "text": corpus[pid]} for pid in ranked[:TOP_K]]


# --- model calls ---

def chat(model, messages, max_tokens):
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        raise PipelineError("OPENROUTER_API_KEY not set")
    t0 = time.perf_counter()
    r = requests.post(
        OPENROUTER_URL,
        headers={"Authorization": f"Bearer {key}"},
        json={"model": model, "messages": messages, "temperature": 0, "max_tokens": max_tokens},
        timeout=120,
    )
    latency = round(time.perf_counter() - t0, 3)
    if r.status_code != 200:
        raise PipelineError(f"{model}: HTTP {r.status_code}: {r.text[:300]}")
    data = r.json()
    choice = data["choices"][0]
    text = choice["message"].get("content")
    if choice.get("finish_reason") == "length" or not text:
        usage = data.get("usage") or {}
        reasoning = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens")
        raise PipelineError(f"{model}: no complete answer (finish_reason={choice.get('finish_reason')}, "
                            f"completion_tokens={usage.get('completion_tokens')}, reasoning_tokens={reasoning})")
    return text, {"requested": model, "served": data.get("model"),
                  "latency_s": latency, "usage": data.get("usage")}


def parse_json(text):
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise PipelineError(f"no JSON object in model output: {text[:300]!r}")
    try:
        return json.loads(m[0])
    except json.JSONDecodeError as e:
        raise PipelineError(f"bad JSON from model ({e}): {text[:300]!r}")


def classify(case, split):
    version, system = load_prompt("classify.md")
    shots = json.loads((PROMPTS / "classify_fewshot.json").read_text(encoding="utf-8"))
    messages = [{"role": "system", "content": system}]
    for s in shots["examples"]:
        if split.get(s["id"]) != "tune":
            raise PipelineError(f"few-shot {s['id']} is not a tune case")
        example, _ = load_case(s["id"])
        answer = {k: s[k] for k in ("intent", "escalate_reason", "rationale")}
        messages.append({"role": "user", "content": case_message(example)})
        messages.append({"role": "assistant", "content": json.dumps(answer)})
    messages.append({"role": "user", "content": case_message(case)})

    text, call = chat(CLASSIFY_MODEL, messages, max_tokens=2000)
    out = parse_json(text)
    intent, reason, checks = out.get("intent"), out.get("escalate_reason"), []
    if intent not in INTENTS:
        raise PipelineError(f"classifier returned intent {intent!r}")
    if intent == "ESC" and reason not in ESCALATE_REASONS:
        raise PipelineError(f"classifier returned ESC with escalate_reason {reason!r}")
    if intent != "ESC" and reason is not None:
        checks.append(f"classifier gave escalate_reason {reason!r} for {intent}; set to null")
        reason = None
    return {"intent": intent, "escalate_reason": reason, "rationale": out.get("rationale"),
            "fewshot_ids": [s["id"] for s in shots["examples"]],
            "versions": {"classify": version, "fewshot": shots["version"]},
            "call": call, "checks": checks}


DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
NAD_SUBTYPES = {"DESCRIPTOR", "PERMITTED_USER", "DOCUMENTATION", "QUALITY", "unknown"}
CANDIDATES = {"NR", "WA", "UN", "CNP", "NAD"}


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _date(v):
    return v == "unknown" or (isinstance(v, str) and DATE.fullmatch(v) and parse_iso(v))


def parse_iso(v):
    try:
        return date.fromisoformat(v)
    except ValueError:
        return None


# Extract output: field -> (valid when present for this intent, applies to which intents or None for all)
EXTRACT_FIELDS = {
    "merchant": (lambda v: isinstance(v, str) and v.strip() != "", None),
    "transaction_date": (_date, None),
    "statement_date": (_date, None),
    "not_yet_on_statement": (lambda v: v in (True, False, "unknown"), None),
    "amount_posted": (lambda v: is_num(v) or v == "unknown", None),
    "amount_disputed": (lambda v: is_num(v) or v == "unknown", None),
    "customer_contacted_merchant": (lambda v: v in (True, False, "unknown"), None),
    "written_notice_received": (lambda v: v in (True, False, "unknown"), None),  # spec section 2 values
    "credit_date": (_date, {"CNP"}),
    "credit_business_days_before_call": (lambda v: is_num(v) or v == "unknown", {"CNP"}),
    "credit_statement_date": (_date, {"CNP"}),
    "statement_closed_without_credit": (lambda v: v in (True, False, "unknown"), {"CNP"}),
    "nad_subtype": (lambda v: v in NAD_SUBTYPES, {"NAD", "ESC"}),
    "candidate_intents": (lambda v: isinstance(v, list) and all(c in CANDIDATES for c in v), {"ESC"}),
}


def validate_facts(facts, intent):
    """Raise PipelineError on an invalid extract output. Fields outside their intent must be null."""
    problems = []
    for k, (valid, intents) in EXTRACT_FIELDS.items():
        if k not in facts:
            problems.append(f"{k} missing")
            continue
        v = facts[k]
        applies = intents is None or intent in intents
        if k == "nad_subtype" and intent == "ESC":
            applies = v is not None  # only when NAD is a candidate
        if not applies:
            if v is not None:
                problems.append(f"{k} should be null for {intent}, got {v!r}")
        elif not valid(v):
            problems.append(f"{k}: invalid value {v!r}")
    extra = sorted(set(facts) - set(EXTRACT_FIELDS))
    if extra:
        problems.append(f"unexpected keys {extra}")
    if problems:
        raise PipelineError("invalid extract output: " + "; ".join(problems))


def extract(case, cls):
    """Facts from the extract model. An invalid output is retried once with the error
    appended; a second invalid output is a pipeline failure.

    Returns (facts, prompt version, [call, ...] one per attempt, first error or None).
    """
    version, system = load_prompt("extract.md")
    esc = f" ({cls['escalate_reason']})" if cls["escalate_reason"] else ""
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": f"{case_message(case)}\n\nIntent: {cls['intent']}{esc}"}]
    text, call = chat(EXTRACT_MODEL, messages, max_tokens=4000)
    try:
        facts = parse_json(text)
        validate_facts(facts, cls["intent"])
        return facts, version, [call], None
    except PipelineError as e:
        first_error = str(e)
    messages += [{"role": "assistant", "content": text},
                 {"role": "user", "content": f"That output was invalid: {first_error}\n"
                                             "Return only the corrected JSON object with exactly the listed keys."}]
    text, retry_call = chat(EXTRACT_MODEL, messages, max_tokens=4000)
    try:
        facts = parse_json(text)
        validate_facts(facts, cls["intent"])
    except PipelineError as e:
        raise PipelineError(f"extract invalid after one retry: {e} (first attempt: {first_error})")
    return facts, version, [call, retry_call], first_error


def generate(case, cls, facts, decision, snippets):
    version, system = load_prompt("note.md")
    esc = f" ({cls['escalate_reason']})" if cls["escalate_reason"] else ""
    shown = "\n".join(f"{s['id']}: {s['text']}" for s in snippets) or "(none)"
    user = (f"{case_message(case)}\n\nIntent: {cls['intent']}{esc}\n\n"
            f"Extracted facts:\n{json.dumps(facts, indent=2)}\n\n"
            f"Decision (policy rules):\n{json.dumps(decision, indent=2)}\n\n"
            f"Policy snippets:\n{shown}")
    text, call = chat(NOTE_MODEL, [{"role": "system", "content": system},
                                   {"role": "user", "content": user}], max_tokens=4000)
    out = parse_json(text)
    if not isinstance(out.get("note"), str):
        raise PipelineError(f"note output missing note: {text[:300]!r}")
    return out["note"], version, call


FACT_FIELDS = ["merchant", "transaction_date", "statement_date", "amount_posted",
               "customer_contacted_merchant", "written_notice_received"]
DECISION_FIELDS = ["next_action", "policy_ids", "within_60_days", "temp_credit_eligible",
                   "notice_link_sent", "amount_disputed"]


def assemble_payload(cls, facts, decision):
    """The write-intent payload, built in code: classifier, extracted facts, rule outputs."""
    payload = {"intent": cls["intent"], "escalate_reason": cls["escalate_reason"]}
    payload.update({k: facts[k] for k in FACT_FIELDS})
    payload.update({k: decision[k] for k in DECISION_FIELDS})
    return {k: payload[k] for k in PAYLOAD_FIELDS}


# --- checks ---

def within_60_days(statement_date, call_date):
    try:
        days = (date.fromisoformat(call_date) - date.fromisoformat(str(statement_date))).days
    except ValueError:
        return None
    return days <= 60


def check_payload(payload, cls, retrieved, call_date):
    """Enforce what code can enforce; record everything changed or doubted."""
    checks = []
    missing = [k for k in PAYLOAD_FIELDS if k not in payload]
    if missing:
        checks.append(f"payload missing fields: {missing}")
    for k in ("intent", "escalate_reason"):
        if payload.get(k) != cls[k]:
            checks.append(f"{k}: model wrote {payload.get(k)!r}, set to classifier's {cls[k]!r}")
            payload[k] = cls[k]
    allowed = {r["id"] for r in retrieved}
    ids = payload.get("policy_ids") or []
    dropped = [p for p in ids if p not in allowed]
    if dropped:
        checks.append(f"policy_ids outside the retrieved set, dropped: {dropped}")
        payload["policy_ids"] = [p for p in ids if p in allowed]
    if payload.get("next_action") not in NEXT_ACTIONS:
        checks.append(f"next_action {payload.get('next_action')!r} is not a spec code")
    elif payload["next_action"] not in ALLOWED_NEXT_ACTIONS[cls["intent"]]:
        checks.append(f"next_action {payload['next_action']} is not allowed for intent {cls['intent']}")
    # CNP: spec section 7 measures the window from the credit's statement, not the
    # charge's statement_date, so this check is skipped (the basis is in the rules trace).
    computed = None if cls["intent"] == "CNP" else within_60_days(payload.get("statement_date"), call_date)
    if computed is not None and payload.get("within_60_days") != computed:
        checks.append(f"within_60_days: model wrote {payload.get('within_60_days')!r}, "
                      f"computed {computed} from statement_date")
    return checks


# --- runs ---

def run_case(case_id, split, out_dir, allow_holdout=False, allow_holdout2=False):
    if case_id not in split:
        raise PipelineError(f"{case_id} is not in split.csv")
    if split[case_id] == "holdout" and not allow_holdout:
        raise PipelineError(f"{case_id} is holdout; pass --holdout to run it")
    if split[case_id] == "holdout2" and not allow_holdout2:
        raise PipelineError(f"{case_id} is holdout2; pass --holdout2 to run it")

    case, stripped = load_case(case_id)
    cls = classify(case, split)
    facts, extract_version, extract_calls, extract_error = extract(case, cls)
    extract_call = extract_calls[0]
    retry = {"extract_retry": extract_calls[1]} if len(extract_calls) > 1 else {}
    rules_out = decide(cls["intent"], cls["escalate_reason"], facts, case["call_date"])
    decision = {k: rules_out[k] for k in DECISION_FIELDS}
    corpus = load_corpus()
    # Same shape as v1's retrieved list, so the review screen still renders it.
    chosen = [{"id": pid, "score": None, "cited_by_intent": False, "text": corpus[pid]}
              for pid in decision["policy_ids"]]
    # The note gets the decision without basis reasons (note-v2 ships; v2b/v2c basis
    # wording failed the length bar). basis stays in the result JSON under rules.outputs.
    note, note_version, note_call = generate(case, cls, facts, decision, chosen)
    payload = assemble_payload(cls, facts, decision)
    checks = cls["checks"] + check_payload(payload, cls, chosen, case["call_date"])
    checks += rules_out["flags"]
    if extract_error:
        checks.append(f"extract retried once after an invalid output: {extract_error}")
    stray = sorted(set(re.findall(POLICY_ID, note)) - set(decision["policy_ids"]))
    if stray:
        checks.append(f"note cites ids the rules didn't choose: {stray}")
    pronouns = sorted({p.lower() for p in re.findall(GENDERED_PRONOUN, note, re.I)})
    if pronouns:
        checks.append(f"note uses gendered pronouns: {pronouns}")

    result = {
        "id": case_id,
        "split": split[case_id],
        "call_date": case["call_date"],
        "intent": cls["intent"],
        "escalate_reason": cls["escalate_reason"],
        "classifier_rationale": cls["rationale"],
        "retrieved": chosen,
        "facts": facts,
        "extract_attempts": len(extract_calls),
        "rules": {"inputs": {"intent": cls["intent"], "escalate_reason": cls["escalate_reason"],
                             "facts": facts, "call_date": case["call_date"]},
                  "outputs": {**decision, "basis": rules_out["basis"]},
                  "trace": rules_out["trace"], "flags": rules_out["flags"]},
        "note": note,
        "payload": payload,
        "checks": checks,
        "is_fewshot_example": case_id in cls["fewshot_ids"],
        "stripped_fields": stripped,
        "models": {"classify": cls["call"]["requested"], "classify_served": cls["call"]["served"],
                   "extract": extract_call["requested"], "extract_served": extract_call["served"],
                   "note": note_call["requested"], "note_served": note_call["served"]},
        "prompt_versions": {**cls["versions"], "extract": extract_version, "note": note_version},
        # A retry is its own entry, so the scorer's cost and latency totals include it.
        "latency_s": {"classify": cls["call"]["latency_s"], "extract": extract_call["latency_s"],
                      **{k: c["latency_s"] for k, c in retry.items()}, "note": note_call["latency_s"]},
        "usage": {"classify": cls["call"]["usage"], "extract": extract_call["usage"],
                  **{k: c["usage"] for k, c in retry.items()}, "note": note_call["usage"]},
    }
    (out_dir / f"{case_id}.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")


def run_ids(ids, allow_holdout=False, allow_holdout2=False):
    """Run each id into runs/<timestamp>/. Failures are logged and the run continues."""
    split = load_split()
    out_dir = RUNS / datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir.mkdir(parents=True)
    failures = []
    for case_id in ids:
        try:
            run_case(case_id, split, out_dir, allow_holdout, allow_holdout2)
            print(f"[ok]   {case_id}")
        except Exception as e:
            failures.append({"id": case_id, "error": f"{type(e).__name__}: {e}"})
            print(f"[fail] {case_id}: {type(e).__name__}: {e}")
    (out_dir / "_failures.json").write_text(json.dumps(failures, indent=2), encoding="utf-8")
    print(f"{len(ids) - len(failures)} written, {len(failures)} failed -> {out_dir}")
    return out_dir, failures


def main():
    ap = argparse.ArgumentParser(description="Run the intake pipeline on transcript ids.")
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--holdout", action="store_true", help="allow holdout ids")
    ap.add_argument("--holdout2", action="store_true", help="allow holdout2 ids")
    args = ap.parse_args()
    _, failures = run_ids(args.ids, allow_holdout=args.holdout, allow_holdout2=args.holdout2)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
