"""Offline regression checks for multi-source retrieval scoring."""
from __future__ import annotations

import unittest

from src.eval.metrics import aggregate, score_question


class RequiredEvidenceTests(unittest.TestCase):
    def test_one_hit_does_not_mean_complete_evidence(self):
        score = score_question(
            "amend", "Which signed terms apply?", ["agreement", "amendment"],
            ["agreement#p1", "agreement#p2", "unrelated", "other", "draft", "amendment"],
        )
        self.assertEqual(score.recall_at_5, 1.0)
        self.assertEqual(score.required_source_recall_at_5, 0.5)
        self.assertEqual(score.complete_required_evidence_at_5, 0.0)
        self.assertEqual(score.required_source_recall_at_10, 1.0)
        self.assertEqual(score.complete_required_evidence_at_10, 1.0)

    def test_unlabeled_evidence_is_not_a_negative_retrieval_score(self):
        absent = score_question("unknown", "Unknown question", [], ["random-doc"])
        valid = score_question("known", "Known question", ["a"], ["a"])
        summary = aggregate([absent, valid])
        self.assertIsNone(absent.required_source_recall_at_5)
        self.assertEqual(summary.n_questions, 2)
        self.assertEqual(summary.n_evidence_questions, 1)
        self.assertEqual(summary.required_source_recall_at_5, 1.0)
        self.assertIsNone(aggregate([absent]).complete_required_evidence_at_5)
        self.assertIsNone(aggregate([]).required_source_recall_at_10)

    def test_zero_retrieval_is_a_real_miss_on_labeled_case(self):
        score = score_question("miss", "Known question", ["a", "b"], [])
        self.assertEqual(score.required_source_recall_at_5, 0.0)
        self.assertEqual(score.complete_required_evidence_at_5, 0.0)


if __name__ == "__main__":
    unittest.main()
