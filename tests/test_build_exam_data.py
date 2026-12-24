"""Unit tests for scripts/build_exam_data.py."""

from __future__ import annotations

import unittest

from scripts.build_exam_data import build_all_exams


class BuildExamDataTests(unittest.TestCase):
    def test_all_exams_parse_with_expected_counts(self) -> None:
        data = build_all_exams()
        self.assertEqual(data["passingScore"], 720)
        self.assertEqual(data["totalQuestions"], 452)

        counts = {exam["id"]: exam["questionCount"] for exam in data["exams"]}
        self.assertEqual(
            counts,
            {
                "question-bank": 32,
                "mock-1": 35,
                "mock-2": 35,
                "mock-3": 35,
                "mock-4": 35,
                "mock-5": 35,
                "mock-6": 35,
                "mock-7": 70,
                "mock-8": 70,
                "mock-9": 35,
                "mock-10": 35,
            },
        )

    def test_every_question_has_options_answer_and_rationale(self) -> None:
        data = build_all_exams()
        for exam in data["exams"]:
            for q in exam["questions"]:
                self.assertIn(q["domain"], data["domains"], f"{exam['id']}:{q['id']}")
                self.assertGreaterEqual(len(q["options"]), 4, f"{exam['id']}:{q['id']}")
                self.assertTrue(q["prompt"].strip(), f"{exam['id']}:{q['id']}")
                self.assertTrue(q["answer"], f"{exam['id']}:{q['id']}")
                self.assertTrue(q["whyCorrect"].strip(), f"{exam['id']}:{q['id']}")
                if q["multiSelect"]:
                    self.assertGreaterEqual(len(q["options"]), 4, f"{exam['id']}:{q['id']}")
                    self.assertEqual(len(q["answer"]), 2, f"{exam['id']}:{q['id']}")


if __name__ == "__main__":
    unittest.main()
