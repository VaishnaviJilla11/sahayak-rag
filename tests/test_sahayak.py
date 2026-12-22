import json
import unittest
from pathlib import Path

from sahayak import Sahayak


ROOT = Path(__file__).resolve().parents[1]


class SahayakTests(unittest.TestCase):
    def setUp(self):
        self.sahayak = Sahayak(ROOT / "data" / "policy-corpus.json")

    def test_answer_has_source_citation(self):
        result = self.sahayak.answer("What percentage is required for the merit scholarship?")
        self.assertFalse(result["abstained"])
        self.assertTrue(result["citations"])
        self.assertEqual(result["citations"][0]["source"], "University Merit Scholarship Notice")

    def test_unrelated_question_abstains(self):
        result = self.sahayak.answer("What is the recipe for biryani?")
        self.assertTrue(result["abstained"])
        self.assertEqual(result["citations"], [])

    def test_evaluation_report_is_reproducible(self):
        questions = json.loads(
            (ROOT / "data" / "evaluation-questions.json").read_text(encoding="utf-8")
        )
        report = self.sahayak.evaluate(questions)
        self.assertGreaterEqual(report["recall_at_3"], 0.6)


if __name__ == "__main__":
    unittest.main()
