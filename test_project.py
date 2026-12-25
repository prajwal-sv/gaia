import json
import io
import unittest
from unittest.mock import patch

from agent import log, parse_action, run_agent
from tools import calculate, is_public_https_url, result_urls


class ProjectTests(unittest.TestCase):
    def test_calculate(self):
        self.assertEqual(calculate("(100 + 150) * 2"), "500")

    def test_reject_non_arithmetic(self):
        with self.assertRaises(ValueError):
            calculate("abs(-1)")

    def test_parse_action(self):
        self.assertEqual(parse_action('```json\n{"tool":"answer","input":"Paris"}\n```')["input"], "Paris")

    @patch("agent.search_web", return_value=["A source says 42"])
    @patch("agent.ask_model")
    def test_agent_uses_tool(self, model, search):
        model.side_effect = [
            json.dumps({"tool": "web", "input": "example"}),
            json.dumps({"tool": "answer", "input": "42"}),
            json.dumps({"answer": "42"}),
        ]
        self.assertEqual(run_agent("What is the answer?"), "42")
        search.assert_called_once_with("example")
        self.assertIn("A source says 42", model.call_args.args[0])

    def test_result_urls(self):
        self.assertEqual(
            result_urls(["Title\nSnippet\nhttps://example.com/article", "Bad\nhttp://localhost/"]),
            {"https://example.com/article"},
        )
        self.assertFalse(is_public_https_url("https://127.0.0.1/"))

    def test_logging_with_ascii_console(self):
        buffer = io.BytesIO()
        console = io.TextIOWrapper(buffer, encoding="ascii", errors="strict")
        with patch("sys.stdout", console):
            log("Article:", "Hayd\u00e9e")
        console.flush()
        self.assertIn(b"Article: Hayd?e", buffer.getvalue())

    @patch("agent.read_web_page", return_value="The article says 42.")
    @patch("agent.search_web", return_value=["Title\nSnippet\nhttps://example.com/article"])
    @patch("agent.ask_model")
    def test_agent_reads_search_result(self, model, search, read_page):
        model.side_effect = [
            json.dumps({"tool": "web", "input": "example"}),
            json.dumps({"tool": "page", "input": "https://example.com/article"}),
            json.dumps({"tool": "answer", "input": "42"}),
            json.dumps({"answer": "42"}),
        ]
        self.assertEqual(run_agent("What is the answer?"), "42")
        read_page.assert_called_once_with("https://example.com/article")
        self.assertIn("The article says 42.", model.call_args.args[0])

    @patch("agent.read_web_page")
    @patch("agent.ask_model")
    def test_page_must_come_from_search(self, model, read_page):
        model.side_effect = [
            json.dumps({"tool": "page", "input": "https://example.com/other"}),
            json.dumps({"tool": "answer", "input": "Unknown"}),
        ]
        with patch("agent.search_web", return_value=[]):
            self.assertEqual(run_agent("Question?"), "Unknown")
        read_page.assert_not_called()

    @patch("agent.search_web", return_value=["Relevant page\nhttps://example.com/article"])
    @patch("agent.find_wikipedia_article", return_value="Page not found.")
    @patch("agent.read_wikipedia", return_value="Page not found.")
    @patch("agent.ask_model")
    def test_missing_wiki_title_uses_web(self, model, wiki, find, search):
        model.side_effect = [
            json.dumps({"tool": "wiki", "input": "a long query"}),
            json.dumps({"tool": "answer", "input": "42"}),
            json.dumps({"answer": "42"}),
        ]
        self.assertEqual(run_agent("Question?"), "42")
        search.assert_called_once_with("a long query")

    @patch("agent.find_wikipedia_article", return_value="Wikipedia search result: Example\n42")
    @patch("agent.read_wikipedia", side_effect=ValueError("lookup failed"))
    @patch("agent.ask_model")
    def test_wiki_search_after_title_failure(self, model, wiki, find):
        model.side_effect = [
            json.dumps({"tool": "wiki", "input": "example facts"}),
            json.dumps({"tool": "answer", "input": "42"}),
            json.dumps({"answer": "42"}),
        ]
        self.assertEqual(run_agent("What is the answer?"), "42")
        find.assert_called_once_with("example facts")


if __name__ == "__main__":
    unittest.main()
