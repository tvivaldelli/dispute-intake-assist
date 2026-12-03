"""Unit tests for backend/rules.py (spec section 7). No API key, no model calls.

Run: .venv\\Scripts\\python.exe -m unittest tests.test_rules -v
"""
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backend.rules import business_days_between, decide  # noqa: E402

CALL = "2026-10-15"  # a Thursday


def ago(days):
    return (date.fromisoformat(CALL) - timedelta(days=days)).isoformat()


def facts(**kw):
    base = {"statement_date": "unknown", "not_yet_on_statement": False, "amount_disputed": "unknown",
            "credit_date": None, "credit_business_days_before_call": None,
            "credit_statement_date": None, "statement_closed_without_credit": None,
            "nad_subtype": None, "candidate_intents": None}
    base.update(kw)
    return base


def run(intent, reason=None, **kw):
    r = decide(intent, reason, facts(**kw), CALL)
    # Every chosen id carries a one-line reason, in policy_ids order.
    assert [b["id"] for b in r["basis"]] == r["policy_ids"], r["basis"]
    assert all(b["reason"] and "\n" not in b["reason"] for b in r["basis"]), r["basis"]
    return r


def reason(r, pid):
    return next(b["reason"] for b in r["basis"] if b["id"] == pid)


class TableRows(unittest.TestCase):
    def test_nr_open_eligible(self):
        r = run("NR", statement_date=ago(12), amount_disputed=89.0)
        self.assertEqual(r["next_action"], "OPEN_DISPUTE")
        self.assertEqual(r["policy_ids"], ["REG-08", "POL-04", "POL-02"])
        self.assertIs(r["temp_credit_eligible"], True)

    def test_nr_open_window_unknown(self):
        r = run("NR", amount_disputed=89.0)
        self.assertEqual(r["next_action"], "OPEN_DISPUTE")
        self.assertEqual(r["within_60_days"], "unknown")

    def test_nr_outside(self):
        r = run("NR", statement_date=ago(61), amount_disputed=89.0)
        self.assertEqual(r["next_action"], "CHARGEBACK_REVIEW")
        self.assertEqual(r["policy_ids"], ["REG-02", "POL-05"])
        self.assertEqual(r["temp_credit_eligible"], "n/a")
        self.assertIs(r["notice_link_sent"], False)

    def test_wa_open_not_eligible(self):
        r = run("WA", statement_date=ago(22), amount_disputed=330.0)
        self.assertEqual(r["next_action"], "OPEN_DISPUTE")
        self.assertEqual(r["policy_ids"], ["REG-01", "POL-04"])
        self.assertIs(r["temp_credit_eligible"], False)

    def test_wa_outside(self):
        r = run("WA", statement_date=ago(75), amount_disputed=30.0)
        self.assertEqual(r["next_action"], "CHARGEBACK_REVIEW")
        self.assertEqual(r["policy_ids"], ["REG-02", "POL-05"])

    def test_un(self):
        r = run("UN", statement_date=ago(15), amount_disputed=4.99)
        self.assertEqual(r["next_action"], "FRAUD_TRANSFER")
        self.assertEqual(r["policy_ids"], ["REG-12", "POL-01"])
        self.assertEqual(r["temp_credit_eligible"], "n/a")
        self.assertIs(r["notice_link_sent"], False)

    def test_cnp_wait(self):
        r = run("CNP", credit_business_days_before_call=4, amount_disputed=79.95)
        self.assertEqual(r["next_action"], "CNP_WAIT")
        self.assertEqual(r["policy_ids"], ["REG-10", "POL-03"])
        self.assertEqual(r["temp_credit_eligible"], "n/a")
        self.assertEqual(r["amount_disputed"], "n/a")

    def test_cnp_past_wait_opens(self):
        r = run("CNP", credit_business_days_before_call=16, statement_date=ago(18), amount_disputed=135.0)
        self.assertEqual(r["next_action"], "OPEN_DISPUTE")
        self.assertEqual(r["policy_ids"], ["REG-10", "POL-03", "POL-04", "POL-02"])

    def test_cnp_statement_closed_without_credit_opens(self):
        r = run("CNP", credit_business_days_before_call=4, statement_closed_without_credit=True,
                amount_disputed=300.0)
        self.assertEqual(r["next_action"], "OPEN_DISPUTE")
        self.assertEqual(r["policy_ids"], ["REG-10", "POL-03", "POL-04"])

    def test_cnp_credit_date_unknown_opens(self):
        r = run("CNP", amount_disputed=460.0)
        self.assertEqual(r["next_action"], "OPEN_DISPUTE")

    def test_cnp_credit_date_instead_of_count(self):
        self.assertEqual(run("CNP", credit_date=ago(7))["next_action"], "CNP_WAIT")    # 5 business days
        self.assertEqual(run("CNP", credit_date=ago(14))["next_action"], "OPEN_DISPUTE")  # 10 business days

    def test_nad_descriptor(self):
        r = run("NAD", nad_subtype="DESCRIPTOR")
        self.assertEqual((r["next_action"], r["policy_ids"]), ("RESOLVE_ON_CALL", ["REG-01"]))

    def test_nad_permitted_user(self):
        r = run("NAD", nad_subtype="PERMITTED_USER")
        self.assertEqual((r["next_action"], r["policy_ids"]), ("RESOLVE_ON_CALL", ["REG-12"]))

    def test_nad_documentation(self):
        r = run("NAD", nad_subtype="DOCUMENTATION")
        self.assertEqual((r["next_action"], r["policy_ids"]), ("RESOLVE_ON_CALL", ["REG-11"]))

    def test_nad_quality(self):
        r = run("NAD", nad_subtype="QUALITY", amount_disputed=76.4)
        self.assertEqual((r["next_action"], r["policy_ids"]), ("CLAIMS_DEFENSES", ["REG-13", "REG-08"]))
        self.assertEqual(r["amount_disputed"], "n/a")
        self.assertEqual(r["temp_credit_eligible"], "n/a")

    def test_nad_subtype_unknown(self):
        r = run("NAD", nad_subtype="unknown")
        self.assertEqual((r["next_action"], r["policy_ids"]), ("RESOLVE_ON_CALL", []))
        self.assertEqual(r["flags"], ["nad_subtype unknown"])

    def test_esc_sop_gap(self):
        r = run("ESC", "SOP_GAP", candidate_intents=["UN"])
        self.assertEqual((r["next_action"], r["policy_ids"]), ("SUPERVISOR", ["POL-06", "REG-12"]))

    def test_esc_low_confidence(self):
        r = run("ESC", "LOW_CONFIDENCE", candidate_intents=["WA", "NR"])
        self.assertEqual(r["policy_ids"], ["REG-01", "REG-08"])  # T38's labeled ids

    def test_esc_low_confidence_nad_subtype_unclear(self):
        r = run("ESC", "LOW_CONFIDENCE", candidate_intents=["CNP", "NAD"], nad_subtype="unknown")
        self.assertEqual(r["policy_ids"], ["REG-10"])  # T39's labeled ids

    def test_esc_low_confidence_nad_subtype_clear(self):
        r = run("ESC", "LOW_CONFIDENCE", candidate_intents=["NR", "NAD"], nad_subtype="DOCUMENTATION")
        self.assertEqual(r["policy_ids"], ["REG-08", "REG-11"])

    def test_esc_quality_candidate_adds_reg13_only(self):
        r = run("ESC", "LOW_CONFIDENCE", candidate_intents=["WA", "NAD"], nad_subtype="QUALITY")
        self.assertEqual(r["policy_ids"], ["REG-01", "REG-13"])  # first regulation in the QUALITY row

    def test_esc_customer_risk(self):
        r = run("ESC", "CUSTOMER_RISK", candidate_intents=[])
        self.assertEqual(r["policy_ids"], ["POL-06"])

    def test_esc_max_three_ids(self):
        r = run("ESC", "SOP_GAP", candidate_intents=["NR", "WA", "UN"])
        self.assertEqual(r["policy_ids"], ["POL-06", "REG-08", "REG-01"])
        self.assertEqual(r["amount_disputed"], "n/a")


class DerivedFields(unittest.TestCase):
    def test_within_60_days_edges(self):
        self.assertIs(run("NR", statement_date=ago(60))["within_60_days"], True)
        self.assertIs(run("NR", statement_date=ago(61))["within_60_days"], False)

    def test_within_60_days_not_yet_on_statement(self):
        self.assertIs(run("UN", not_yet_on_statement=True)["within_60_days"], True)

    def test_within_60_days_unknown(self):
        self.assertEqual(run("WA")["within_60_days"], "unknown")

    def test_near_window_adds_reg02(self):
        for d in (55, 60):
            self.assertIn("REG-02", run("NR", statement_date=ago(d), amount_disputed=300.0)["policy_ids"])
        self.assertNotIn("REG-02", run("NR", statement_date=ago(54), amount_disputed=300.0)["policy_ids"])
        self.assertNotIn("REG-02", run("WA", amount_disputed=30.0)["policy_ids"])

    def test_temp_credit_eligible(self):
        self.assertIs(run("NR", amount_disputed=249.99)["temp_credit_eligible"], True)
        self.assertIs(run("NR", amount_disputed=250)["temp_credit_eligible"], False)
        self.assertIs(run("NR", amount_disputed="unknown")["temp_credit_eligible"], False)
        self.assertEqual(run("UN", amount_disputed=10.0)["temp_credit_eligible"], "n/a")

    def test_notice_link_sent(self):
        self.assertIs(run("NR", amount_disputed=10.0)["notice_link_sent"], True)
        for intent, kw in [("UN", {}), ("NAD", {"nad_subtype": "DESCRIPTOR"}),
                           ("CNP", {"credit_business_days_before_call": 2}), ("ESC", {})]:
            self.assertIs(run(intent, "CUSTOMER_RISK" if intent == "ESC" else None, **kw)["notice_link_sent"], False)

    def test_amount_disputed_carried_or_na(self):
        self.assertEqual(run("NR", amount_disputed=89.0)["amount_disputed"], 89.0)
        self.assertEqual(run("UN", amount_disputed="unknown")["amount_disputed"], "unknown")
        self.assertEqual(run("NR", statement_date=ago(70), amount_disputed=89.0)["amount_disputed"], 89.0)
        self.assertEqual(run("NAD", nad_subtype="DESCRIPTOR", amount_disputed=42.0)["amount_disputed"], "n/a")

    def test_business_days(self):
        thu = date.fromisoformat(CALL)
        self.assertEqual(thu.weekday(), 3)
        self.assertEqual(business_days_between(thu - timedelta(days=7), thu), 5)  # spans a weekend
        self.assertEqual(business_days_between(thu - timedelta(days=13), thu), 9)
        self.assertEqual(business_days_between(thu - timedelta(days=14), thu), 10)
        self.assertEqual(run("CNP", credit_date=ago(13))["next_action"], "CNP_WAIT")
        self.assertEqual(run("CNP", credit_business_days_before_call=10)["next_action"], "OPEN_DISPUTE")

    def test_cnp_window_credit_statement_not_closed(self):
        r = run("CNP", credit_business_days_before_call=12, statement_closed_without_credit=False,
                statement_date=ago(90))
        self.assertIs(r["within_60_days"], True)

    def test_cnp_window_earlier_statement_within(self):
        r = run("CNP", credit_business_days_before_call=12, statement_date=ago(30))
        self.assertIs(r["within_60_days"], True)
        self.assertNotIn("REG-02", run("CNP", statement_date=ago(57))["policy_ids"])  # needs the credit's own date

    def test_cnp_trace_records_skipped_check(self):
        self.assertTrue(any("check skipped for CNP" in t for t in run("CNP")["trace"]))


class BasisReasons(unittest.TestCase):
    def test_reg08_on_quality_draws_the_line(self):
        r = run("NAD", nad_subtype="QUALITY")
        self.assertEqual(reason(r, "REG-08"),
                         "draws the line: quality complaints on accepted goods are not billing errors.")

    def test_reg02_near_window_deadline(self):
        r = run("NR", statement_date=ago(57), amount_disputed=300.0)
        text = reason(r, "REG-02")
        deadline = (date.fromisoformat(ago(57)) + timedelta(days=60)).isoformat()
        self.assertIn("57 days since the " + ago(57) + " statement", text)
        self.assertIn(f"received by {deadline} (statement date plus 60 days)", text)
        self.assertIn("3 days left", text)
        self.assertTrue(any(f"REG-02 deadline {deadline} is rule-derived" in t and "not said on the call" in t
                            for t in r["trace"]))

    def test_reg02_cnp_uses_credit_statement(self):
        r = run("CNP", credit_business_days_before_call=15, credit_statement_date=ago(60),
                statement_date=ago(90), statement_closed_without_credit=True, amount_disputed=50.0)
        self.assertIn("60 days since the " + ago(60) + " statement", reason(r, "REG-02"))
        self.assertIn("0 days left", reason(r, "REG-02"))

    def test_reg02_outside_window(self):
        r = run("WA", statement_date=ago(75), amount_disputed=30.0)
        self.assertIn("has passed: 75 days", reason(r, "REG-02"))
        self.assertFalse(any("rule-derived" in t for t in r["trace"]))

    def test_pol02_names_amount(self):
        self.assertIn("$89.00", reason(run("NR", amount_disputed=89.0), "POL-02"))

    def test_pol03_reasons(self):
        self.assertIn("4 business days old, inside", reason(run("CNP", credit_business_days_before_call=4), "POL-03"))
        self.assertIn("statement closed without the credit",
                      reason(run("CNP", credit_business_days_before_call=4, statement_closed_without_credit=True), "POL-03"))
        self.assertIn("credit date is unknown", reason(run("CNP"), "POL-03"))

    def test_esc_reason_follows_candidate_not_id(self):
        wa = run("ESC", "LOW_CONFIDENCE", candidate_intents=["WA", "CNP"])
        nad = run("ESC", "LOW_CONFIDENCE", candidate_intents=["NAD", "CNP"], nad_subtype="DESCRIPTOR")
        self.assertIn("wrong-amount", reason(wa, "REG-01"))
        self.assertIn("unrecognized descriptor", reason(nad, "REG-01"))
        self.assertIn("reason code SOP_GAP", reason(run("ESC", "SOP_GAP", candidate_intents=["UN"]), "POL-06"))


class ClaudeMdCases(unittest.TestCase):
    """The three tests decided at earlier gates (CLAUDE.md)."""

    def test_cnp_open_eligible_credit_statement_55_to_60(self):
        for d in (55, 60):
            r = run("CNP", credit_business_days_before_call=15, credit_statement_date=ago(d),
                    statement_closed_without_credit=True, amount_disputed=120.0)
            self.assertEqual(r["next_action"], "OPEN_DISPUTE")
            self.assertEqual(sorted(r["policy_ids"]), sorted(["REG-10", "POL-03", "POL-04", "POL-02", "REG-02"]))

    def test_cnp_outside_window(self):
        r = run("CNP", credit_business_days_before_call=15, credit_statement_date=ago(65),
                statement_closed_without_credit=True, amount_disputed=120.0)
        self.assertEqual(r["next_action"], "CHARGEBACK_REVIEW")
        self.assertEqual(r["policy_ids"], ["REG-02", "POL-05"])
        self.assertEqual(r["amount_disputed"], 120.0)

    def test_cnp_only_earlier_statement_over_60_is_unknown_never_false(self):
        r = run("CNP", credit_business_days_before_call=15, statement_date=ago(75), amount_disputed=120.0)
        self.assertEqual(r["within_60_days"], "unknown")
        self.assertEqual(r["next_action"], "OPEN_DISPUTE")


if __name__ == "__main__":
    unittest.main()
