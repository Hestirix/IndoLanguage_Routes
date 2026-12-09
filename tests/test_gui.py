"""Integration checks for the GUI boundary, using the original real-data CLI."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from gui_adapter import IntegrationError, PROJECT_DIR, parse_report, run_search


class AdapterTests(unittest.TestCase):
    def test_asche_real_data_and_unicode(self):
        report = run_search("  ASCHE  ")
        self.assertEqual(report.total, 2)
        self.assertEqual([m.language for m in report.matches], ["German", "Middle High German"])
        self.assertEqual([g.identifier for g in report.groups], ["178"])
        group = report.groups[0]
        self.assertEqual(group.root, "*h₂eh₁s-")
        self.assertEqual(group.root_language, "Proto-Indo-European")
        self.assertEqual(group.total_related, 31)
        self.assertEqual(len(group.related), 20)
        self.assertIn({"Word": "asche", "Language": "Middle High German"}, group.related)
        self.assertIn({"Word": "ashes", "Language": "English"}, group.related)
        self.assertEqual(report.matches[1].reported_sets, [])

    def test_meaning_blood(self):
        report = run_search("blood", "meaning")
        self.assertEqual(report.total, 152)
        self.assertEqual(len(report.groups), 15)
        self.assertTrue(all(m.meaning == "blood" for m in report.matches))
        self.assertEqual(len({g.identifier for g in report.groups}), len(report.groups))

    def test_empty_unknown_and_stdin_validation(self):
        for query in ("", "   ", "Asche\n3", "Asche\r3", "a\t", "a\x00", "x" * 201):
            with self.subTest(query=query), self.assertRaises(ValueError):
                run_search(query)
        self.assertEqual(run_search("not-a-record-xyz987").total, 0)
        # Shell punctuation remains literal search text; nothing executes.
        self.assertEqual(run_search("$(not-a-command); & nope").total, 0)

    def test_other_working_directory(self):
        previous = Path.cwd()
        with tempfile.TemporaryDirectory() as folder:
            try:
                os.chdir(folder)
                self.assertEqual(run_search("Asche").total, 2)
            finally:
                # Windows cannot remove a directory while it is the process cwd.
                os.chdir(previous)

    def test_corrupt_report_is_not_silently_presented(self):
        report = run_search("Asche")
        for broken in (report.transcript.replace("Total search matches: 2", "Total search matches: 9"),
                       report.transcript.replace("Showing: 20", "Showing: 19"),
                       report.transcript.replace("Recorded Root:", "Ancestral Root:"),
                       report.transcript[:-10]):
            with self.assertRaises(IntegrationError) as ctx:
                parse_report(broken, "Asche", "word")
            self.assertEqual(ctx.exception.transcript, broken)

    def test_timeout_and_backend_failure(self):
        with patch("gui_adapter.subprocess.run", side_effect=subprocess.TimeoutExpired("main.py", 30)):
            with self.assertRaisesRegex(IntegrationError, "longer than"):
                run_search("Asche")
        with patch("gui_adapter.subprocess.run", return_value=subprocess.CompletedProcess([], 1, "", "missing data")):
            with self.assertRaises(IntegrationError) as ctx:
                run_search("Asche")
            self.assertIn("missing data", ctx.exception.transcript)

    def test_original_terminal_repeated_searches_and_empty_input(self):
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        result = subprocess.run(
            [sys.executable, "-B", str(PROJECT_DIR / "main.py")],
            input="1\nAsche\n2\nblood\n1\n\n1\nnot-a-record-xyz987\n1\nAsche\n3\n",
            text=True, encoding="utf-8", capture_output=True, env=env, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("Total search matches: 2\n"), 2)
        self.assertEqual(result.stdout.count("Total search matches: 0\n"), 2)
        self.assertIn("Total search matches: 152\n", result.stdout)
        self.assertIn("Thank you for using Language Routes!", result.stdout)


class InterfaceTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(PROJECT_DIR / "app.py"), default_timeout=30).run()
        self.assertFalse(self.app.exception)

    def button(self, label):
        return next(b for b in self.app.button if b.label == label)

    def submit(self, query, mode="Word"):
        self.app.radio(key="mode").set_value(mode)
        self.app.text_input(key="query").set_value(query)
        self.button("Explore connections").click().run()
        self.assertFalse(self.app.exception)

    def test_launch_about_and_empty_validation(self):
        self.assertEqual([t.label for t in self.app.tabs], ["Explore languages", "About the project"])
        self.assertTrue(any("Dennis and Neylan" in m.value for m in self.app.markdown))
        self.submit("")
        self.assertIn("Enter a word or meaning", self.app.error[0].value)

    def test_asche_display_then_unknown_then_repeat_then_clear(self):
        self.submit("Asche")
        self.assertEqual(self.app.metric[0].value, "2")
        self.assertEqual(self.app.dataframe[0].value["Language"].tolist(), ["German", "Middle High German"])
        self.assertTrue(any(t.value == "*h₂eh₁s-" for t in self.app.text))
        self.assertEqual(len(self.app.dataframe[1].value), 20)
        self.submit("not-a-record-xyz987")
        self.assertTrue(any("No matching records" in m.value for m in self.app.info))
        self.assertEqual(len(self.app.dataframe), 0)
        self.submit("asche")
        self.assertEqual(self.app.metric[0].value, "2")
        self.button("Clear search").click().run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.text_input(key="query").value, "")
        self.assertIsNone(self.app.session_state["report"])
        self.assertEqual(len(self.app.dataframe), 0)

    def test_blood_examples_pagination_and_reset(self):
        self.button("blood · meaning").click().run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.metric[0].value, "152")
        self.assertEqual(self.app.metric[2].value, "15")
        self.assertEqual(len(self.app.dataframe[0].value), 25)
        self.app.number_input(key="match_page").set_value(7).run()
        self.assertFalse(self.app.exception)
        self.assertEqual(len(self.app.dataframe[0].value), 2)
        self.app.number_input(key="group_page").set_value(3).run()
        self.assertFalse(self.app.exception)
        self.assertEqual(len(self.app.expander), 4)  # Three groups + original output.
        self.button("Asche · word").click().run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.metric[0].value, "2")
        self.assertEqual(len(self.app.number_input), 0)

    def test_integration_failure_shows_diagnostic_and_recovers(self):
        with patch("gui_adapter.run_search", side_effect=IntegrationError("Example failure", "diagnostic")):
            self.submit("Asche")
        self.assertEqual(self.app.error[0].value, "Example failure")
        self.assertEqual(self.app.code[0].value, "diagnostic")
        self.submit("Asche")
        self.assertEqual(self.app.metric[0].value, "2")


if __name__ == "__main__":
    unittest.main()
