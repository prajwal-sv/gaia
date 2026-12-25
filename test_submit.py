import unittest
from unittest.mock import patch

from submit_local import check_answers, public_space_link


class SubmissionTests(unittest.TestCase):
    def test_complete_answers(self):
        check_answers([{"task_id": "a", "submitted_answer": "42"}], [{"task_id": "a"}])

    def test_missing_or_duplicate_answers(self):
        questions = [{"task_id": "a"}, {"task_id": "b"}]
        with self.assertRaises(ValueError):
            check_answers([{"task_id": "a", "submitted_answer": "42"}], questions)
        with self.assertRaises(ValueError):
            check_answers([{"task_id": "a", "submitted_answer": "42"}] * 2, questions)

    def test_invalid_space_name(self):
        with self.assertRaises(ValueError):
            public_space_link("student", "../other")

    @patch("submit_local.requests.get")
    def test_private_space_rejected(self, get):
        get.return_value.json.return_value = {"id": "student/gaia", "private": True}
        with self.assertRaises(ValueError):
            public_space_link("student", "gaia")

    @patch("submit_local.requests.get")
    def test_public_space_link(self, get):
        get.return_value.json.return_value = {"id": "student/gaia", "private": False}
        self.assertEqual(public_space_link("student", "gaia"), "https://huggingface.co/spaces/student/gaia/tree/main")


if __name__ == "__main__":
    unittest.main()
