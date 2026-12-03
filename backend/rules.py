"""Policy basis rules: spec section 7, applied in code.

Pure functions, no model calls. `decide` takes the classifier's intent and escalate
reason, the extracted facts, and the call date, and returns next_action, policy_ids,
the derived payload fields, and a trace of which rule fired and why.
"""
from datetime import date, timedelta

UNKNOWN = "unknown"
WINDOW_DAYS = 60
NEAR_WINDOW = (55, 60)      # add REG-02 in the NR, WA, CNP open rows
CNP_WAIT_BUSINESS_DAYS = 10
TEMP_CREDIT_LIMIT = 250
MAX_ESC_IDS = 3

# Regulation for an intent (used by the ESC row).
INTENT_REG = {"NR": "REG-08", "WA": "REG-01", "UN": "REG-12", "CNP": "REG-10"}
NAD_ROWS = {
    "DESCRIPTOR": ("RESOLVE_ON_CALL", ["REG-01"]),
    "PERMITTED_USER": ("RESOLVE_ON_CALL", ["REG-12"]),
    "DOCUMENTATION": ("RESOLVE_ON_CALL", ["REG-11"]),
    "QUALITY": ("CLAIMS_DEFENSES", ["REG-13", "REG-08"]),
}
# amount_disputed carries the extracted value for these actions, n/a otherwise.
AMOUNT_ACTIONS = {"OPEN_DISPUTE", "FRAUD_TRANSFER", "CHARGEBACK_REVIEW"}


def parse_date(value):
    try:
        return date.fromisoformat(str(value))
    except (TypeError, ValueError):
        return None


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def days_before(earlier, call_date):
    """Calendar days from `earlier` to the call, or None if either date is unknown."""
    a, b = parse_date(earlier), parse_date(call_date)
    return (b - a).days if a and b else None


def business_days_between(start, end):
    """Weekdays after `start` up to and including `end`. No holiday calendar (a known limit)."""
    count, d = 0, start
    while d < end:
        d += timedelta(days=1)
        if d.weekday() < 5:
            count += 1
    return count


def credit_age(facts, call_date):
    """Business days from the CNP credit to the call: a stated count, else the credit date."""
    n = facts.get("credit_business_days_before_call")
    if is_number(n):
        return int(n), f"stated as {n} business days before the call"
    credit, call = parse_date(facts.get("credit_date")), parse_date(call_date)
    if credit and call:
        n = business_days_between(credit, call)
        return n, f"credit dated {credit}, {n} business days before the call"
    return None, "credit date unknown"


def window(intent, facts, call_date):
    """(within_60_days, days for the near-window rule or None, basis)."""
    if intent != "CNP":
        d = days_before(facts.get("statement_date"), call_date)
        if d is not None:
            return d <= WINDOW_DAYS, d, f"statement {d} days before the call"
        if facts.get("not_yet_on_statement") is True:
            return True, None, "charge not yet on a statement"
        return UNKNOWN, None, "statement date unknown"
    # CNP: the statement where the credit should have appeared (REG-02).
    d = days_before(facts.get("credit_statement_date"), call_date)
    if d is not None:
        return d <= WINDOW_DAYS, d, f"credit's statement {d} days before the call"
    if facts.get("statement_closed_without_credit") is False:
        return True, None, "credit's statement has not closed yet"
    d = days_before(facts.get("statement_date"), call_date)
    if d is not None:
        if d <= WINDOW_DAYS:
            return True, None, f"only an earlier statement given, {d} days before the call; the credit's statement is no older"
        return UNKNOWN, None, f"only an earlier statement given, {d} days before the call; unknown, never false"
    if facts.get("not_yet_on_statement") is True:
        return True, None, "charge not yet on a statement"
    return UNKNOWN, None, "no statement date for the credit"


def candidate_ids(candidates, nad_subtype):
    """ESC: the regulation for each candidate intent, the first regulation in its row
    (Gate 1). A NAD candidate adds its subtype row's first id, only when the subtype is clear."""
    ids = []
    for c in candidates or []:
        if c in INTENT_REG:
            ids.append(INTENT_REG[c])
        elif c == "NAD" and nad_subtype in NAD_ROWS:
            ids.append(NAD_ROWS[nad_subtype][1][0])
    return ids


def dedupe(ids):
    return list(dict.fromkeys(ids))


def money(v):
    return f"${v:,.2f}"


# One-line reason for a candidate's regulation in the ESC row, keyed by candidate
# (REG-01 and REG-12 can each come from two different candidates).
CANDIDATE_REASON = {
    "NR": "possible not-received issue: goods or services not delivered as agreed are a billing error.",
    "WA": "possible wrong-amount issue: defines what counts as a billing error.",
    "UN": "possible unauthorized use: someone other than the cardholder made the charge without authority.",
    "CNP": "possible missing merchant credit: a credit that hasn't posted is a billing error.",
    "NAD:DESCRIPTOR": "possible unrecognized descriptor: a request to clarify a charge the cardholder made.",
    "NAD:PERMITTED_USER": "possible permitted user: a charge by someone the cardholder authorized is not unauthorized use.",
    "NAD:DOCUMENTATION": "possible documentation request: a receipt request without a claimed error does not start the billing-error process.",
    "NAD:QUALITY": "possible quality complaint: a claim against the issuer only under the claims-and-defenses limits.",
}


def candidate_reason(pid, candidates, nad_subtype):
    reasons = []
    for c in candidates or []:
        if INTENT_REG.get(c) == pid:
            reasons.append(CANDIDATE_REASON[c])
        elif c == "NAD" and nad_subtype in NAD_ROWS and NAD_ROWS[nad_subtype][1][0] == pid:
            reasons.append(CANDIDATE_REASON[f"NAD:{nad_subtype}"])
    return " ".join(dict.fromkeys(reasons))


def basis_reason(pid, c):
    """One-line reason why `pid` applies to this case. `c` is the decision context."""
    intent, action = c["intent"], c["action"]
    if intent == "ESC":
        if pid == "POL-06":
            return f"escalate to a supervisor with reason code {c['escalate_reason']}."
        return candidate_reason(pid, c["candidates"], c["nad_subtype"])
    if pid == "REG-02":
        if action == "CHARGEBACK_REVIEW":
            return (f"the 60-day window has passed: {c['days']} days since the {c['statement']} statement"
                    f"{' where the credit should have appeared' if intent == 'CNP' else ''}.")
        return (f"near the end of the 60-day window: {c['days']} days since the {c['statement']} statement; "
                f"written notice must be received by {c['deadline']} (statement date plus 60 days), "
                f"{c['days_left']} days left.")
    if pid == "REG-08":
        if intent == "NAD":
            return "draws the line: quality complaints on accepted goods are not billing errors."
        return "not delivered as agreed is a billing error (refused, different, wrong quantity, late, or misdelivered)."
    if pid == "REG-01":
        if intent == "NAD":
            return "a request to clarify a charge; the cardholder confirmed the purchase, so no billing error is claimed."
        return "defines what counts as a billing error; the disputed amount is the error claimed."
    if pid == "REG-10":
        return "a merchant credit that hasn't posted is a billing error."
    if pid == "POL-03":
        if action == "CNP_WAIT":
            return (f"the merchant credit is {c['age']} business days old, inside the 10-business-day wait: "
                    "set the expectation and schedule a follow-up.")
        if c["closed"] is True:
            return "a statement closed without the credit, so the wait does not apply."
        if c["age"] is not None:
            return f"the merchant credit is {c['age']} business days old, past the 10-business-day wait."
        return "the credit date is unknown; the wait needs a known date, so it does not apply."
    if pid == "POL-04":
        return "send the written-notice link the same day; the cardholder's submission is the written notice, not the call."
    if pid == "POL-02":
        return f"temporary credit at intake: the disputed amount, {money(c['amount'])}, is under $250."
    if pid == "POL-05":
        return "outside the window: log the claim and route to network chargeback review; don't promise statutory protections."
    if pid == "REG-12":
        if intent == "NAD":
            return "a charge by someone the cardholder gave the card or permission to use is not unauthorized use."
        return "unauthorized use: liability is capped at the lesser of $50 or charges before notice; notice can be by phone."
    if pid == "POL-01":
        return "route to the fraud team on this call: block the card, reissue, open a fraud claim; not a billing dispute only."
    if pid == "REG-11":
        return "a receipt request without a claimed error does not start the billing-error process."
    if pid == "REG-13":
        return ("quality complaint on accepted goods: a claim against the issuer if the cardholder tried in good faith "
                "with the merchant, the purchase was over $50, and it was in-state or within 100 miles.")
    raise ValueError(f"no basis reason for {pid}")


def decide(intent, escalate_reason, facts, call_date):
    trace, flags = [], []
    within, near_days, basis = window(intent, facts, call_date)
    trace.append(f"within_60_days {within}: {basis}")
    if intent == "CNP":
        trace.append("within_60_days check skipped for CNP: section 7 uses the credit's statement")
    near = near_days is not None and NEAR_WINDOW[0] <= near_days <= NEAR_WINDOW[1]
    open_row = False
    age = closed = None

    if intent in ("NR", "WA"):
        if within is False:
            action, ids = "CHARGEBACK_REVIEW", ["REG-02", "POL-05"]
            trace.append(f"{intent}: outside the window -> CHARGEBACK_REVIEW")
        else:
            action, ids, open_row = "OPEN_DISPUTE", [INTENT_REG[intent], "POL-04"], True
            trace.append(f"{intent}: window {within} -> OPEN_DISPUTE")
    elif intent == "CNP":
        age, age_basis = credit_age(facts, call_date)
        closed = facts.get("statement_closed_without_credit")
        trace.append(f"credit age: {age_basis}; statement closed without credit: {closed}")
        if age is not None and age < CNP_WAIT_BUSINESS_DAYS and closed is not True:
            action, ids = "CNP_WAIT", ["REG-10", "POL-03"]
            trace.append(f"CNP: credit {age} business days old, no statement closed without it -> CNP_WAIT")
        elif within is False:
            action, ids = "CHARGEBACK_REVIEW", ["REG-02", "POL-05"]
            trace.append("CNP: past the wait, outside the window -> CHARGEBACK_REVIEW")
        else:
            action, ids, open_row = "OPEN_DISPUTE", ["REG-10", "POL-03", "POL-04"], True
            trace.append("CNP: wait does not apply -> OPEN_DISPUTE")
    elif intent == "UN":
        action, ids = "FRAUD_TRANSFER", ["REG-12", "POL-01"]
        trace.append("UN -> FRAUD_TRANSFER")
    elif intent == "NAD":
        subtype = facts.get("nad_subtype")
        if subtype in NAD_ROWS:
            action, ids = NAD_ROWS[subtype][0], list(NAD_ROWS[subtype][1])
            trace.append(f"NAD {subtype} -> {action}")
        else:
            action, ids = "RESOLVE_ON_CALL", []
            flags.append("nad_subtype unknown")
            trace.append(f"NAD subtype {subtype!r} -> RESOLVE_ON_CALL, no policy ids")
    elif intent == "ESC":
        action = "SUPERVISOR"
        cands = facts.get("candidate_intents") or []
        regs = candidate_ids(cands, facts.get("nad_subtype"))
        if escalate_reason == "SOP_GAP":
            ids = ["POL-06"] + regs
        elif escalate_reason == "LOW_CONFIDENCE":
            ids = regs
        else:  # CUSTOMER_RISK
            ids = ["POL-06"]
        ids = dedupe(ids)[:MAX_ESC_IDS]
        trace.append(f"ESC {escalate_reason}, candidates {cands} -> SUPERVISOR")
    else:
        raise ValueError(f"unknown intent {intent!r}")

    amount = facts.get("amount_disputed")
    if action == "OPEN_DISPUTE":
        eligible = is_number(amount) and amount < TEMP_CREDIT_LIMIT
        trace.append(f"temp credit: amount {amount} -> {eligible}")
    else:
        eligible = "n/a"
    if open_row and eligible:
        ids.append("POL-02")
    ctx = {"intent": intent, "action": action, "escalate_reason": escalate_reason,
           "age": age, "closed": closed, "amount": amount, "days": near_days,
           "candidates": facts.get("candidate_intents"), "nad_subtype": facts.get("nad_subtype")}
    if near_days is not None:
        statement = parse_date(facts.get("credit_statement_date" if intent == "CNP" else "statement_date"))
        deadline = statement + timedelta(days=WINDOW_DAYS)
        ctx.update(statement=statement.isoformat(), deadline=deadline.isoformat(),
                   days_left=(deadline - parse_date(call_date)).days)
    if open_row and near:
        ids.append("REG-02")
        trace.append(f"near the window end ({near_days} days) -> REG-02")
        trace.append(f"REG-02 deadline {ctx['deadline']} is rule-derived (statement date plus 60 days), "
                     "not said on the call")

    ids = dedupe(ids)
    return {
        "next_action": action,
        "policy_ids": ids,
        "basis": [{"id": pid, "reason": basis_reason(pid, ctx)} for pid in ids],
        "within_60_days": within,
        "temp_credit_eligible": eligible,
        "notice_link_sent": action == "OPEN_DISPUTE",
        "amount_disputed": amount if action in AMOUNT_ACTIONS else "n/a",
        "trace": trace,
        "flags": flags,
    }
