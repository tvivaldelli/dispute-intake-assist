"""Extract retry path in backend/main.py, with the model call stubbed. No API key.

Run: .venv\\Scripts\\python.exe -m unittest tests.test_extract_retry -v
"""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backend import main  # noqa: E402

CASE = {"call_date": "2026-10-15", "turns": ["Agent: Thanks for calling.", "Customer: Two problems."]}
CLS = {"intent": "ESC", "escalate_reason": "LOW_CONFIDENCE"}
VALID = {"merchant": "Lumen & Loft Decor", "transaction_date": "2026-09-07", "statement_date": "unknown",
         "not_yet_on_statement": "unknown", "amount_posted": 310.0, "amount_disputed": "unknown",
         "customer_contacted_merchant": True, "written_notice_received": "unknown",
         "credit_date": None, "credit_business_days_before_call": None, "credit_statement_date": None,
         "statement_closed_without_credit": None, "nad_subtype": None, "candidate_intents": ["CNP", "NAD"]}
# The shape T39 returned in tune-v2b: candidate_intents keyed by escalate reason.
INVALID = {**VALID, "candidate_intents": {"LOW_CONFIDENCE": ["NR"], "SOP_GAP": [], "CUSTOMER_RISK": []}}


def stub(*outputs):
    """A chat() stand-in that returns the given outputs in order and records each call's messages."""
    calls = []

    def chat(model, messages, max_tokens):
        calls.append([dict(m) for m in messages])
        text = outputs[len(calls) - 1]
        return text, {"requested": model, "served": model, "latency_s": 0.1, "usage": {"cost": 0.0001}}
    return chat, calls


class ExtractRetry(unittest.TestCase):
    def test_valid_first_try(self):
        chat, calls = stub(json.dumps(VALID))
        with mock.patch.object(main, "chat", chat):
            facts, version, attempts, error = main.extract(CASE, CLS)
        self.assertEqual(facts, VALID)
        self.assertEqual(version, "extract-v1")
        self.assertEqual((len(attempts), error, len(calls)), (1, None, 1))

    def test_invalid_then_valid_retries_once_with_the_error(self):
        chat, calls = stub(json.dumps(INVALID), json.dumps(VALID))
        with mock.patch.object(main, "chat", chat):
            facts, _, attempts, error = main.extract(CASE, CLS)
        self.assertEqual(facts, VALID)
        self.assertEqual(len(attempts), 2)
        self.assertIn("candidate_intents: invalid value", error)
        retry_messages = calls[1]
        self.assertEqual(retry_messages[-2], {"role": "assistant", "content": json.dumps(INVALID)})
        self.assertIn(error, retry_messages[-1]["content"])
        self.assertEqual(retry_messages[:2], calls[0])  # same system prompt and case

    def test_unparseable_then_valid_retries(self):
        chat, _ = stub("I think the facts are...", json.dumps(VALID))
        with mock.patch.object(main, "chat", chat):
            _, _, attempts, error = main.extract(CASE, CLS)
        self.assertEqual(len(attempts), 2)
        self.assertIn("no JSON object", error)

    def test_invalid_twice_is_a_pipeline_failure(self):
        chat, calls = stub(json.dumps(INVALID), json.dumps(INVALID))
        with mock.patch.object(main, "chat", chat):
            with self.assertRaisesRegex(main.PipelineError, "invalid after one retry"):
                main.extract(CASE, CLS)
        self.assertEqual(len(calls), 2)  # one retry, no more


if __name__ == "__main__":
    unittest.main()
