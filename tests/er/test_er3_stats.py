"""ER3: plug-in `stats` and the report file (docs/extension-requests.md)."""
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import textwerk as tw

TEXT = "Frische  Äpfel\n\naus dem Seeland  heute"


class StatsTest(tw.ToolTestCase):

    def setUp(self):
        super().setUp()
        self.report = self.tmp / "report.json"
        self.source = self.write_input(TEXT)

    def run_tool(self, *extra):
        return tw.run("run", "--input", self.source, "--output", self.out, *extra)

    def read_report(self):
        return json.loads(self.report.read_bytes().decode("utf-8"))

    def test_stats_is_listed(self):
        self.assertIn("stats", tw.plugin_names())

    def test_report(self):
        result = self.run_tool("--plugin", "stats", "--report", self.report)
        self.assertExit(result, 0)
        self.assertEqual(self.read_report(),
                         {"stats": {"characters": len(TEXT), "words": 6, "lines": 3}})

    def test_text_is_unchanged(self):
        result = self.run_tool("--plugin", "stats", "--report", self.report)
        self.assertExit(result, 0)
        self.assertEqual(self.out.read_bytes(), self.source.read_bytes())

    def test_counts_the_text_at_its_position_in_the_chain(self):
        result = self.run_tool("--plugin", "squeeze", "--plugin", "stats", "--report", self.report)
        self.assertExit(result, 0)
        squeezed = "Frische Äpfel\n\naus dem Seeland heute\n"
        self.assertEqual(self.read_report(),
                         {"stats": {"characters": len(squeezed), "words": 6, "lines": 3}})
        self.assertEqual(self.out.read_bytes().decode("utf-8"), squeezed)

    def test_empty_text(self):
        self.source = self.write_input("", name="empty.txt")
        result = self.run_tool("--plugin", "stats", "--report", self.report)
        self.assertExit(result, 0)
        self.assertEqual(self.read_report(), {"stats": {"characters": 0, "words": 0, "lines": 0}})

    def test_without_report_option_the_run_succeeds(self):
        result = self.run_tool("--plugin", "stats")
        self.assertExit(result, 0)
        self.assertEqual(self.out.read_bytes(), self.source.read_bytes())

    def test_report_without_results_is_an_empty_object(self):
        result = self.run_tool("--plugin", "squeeze", "--report", self.report)
        self.assertExit(result, 0)
        self.assertEqual(self.read_report(), {})

    def test_report_without_any_plugin(self):
        result = self.run_tool("--report", self.report)
        self.assertExit(result, 0)
        self.assertEqual(self.read_report(), {})

    def test_no_report_when_the_run_fails(self):
        self.report.write_text("keep me", encoding="utf-8")
        result = self.run_tool("--plugin", "stats", "--plugin", "no-such-plugin-xyz",
                               "--report", self.report)
        self.assertExit(result, 3)
        self.assertEqual(self.report.read_text(encoding="utf-8"), "keep me")
        self.assertFalse(self.out.exists(), "output must not be created on error")


if __name__ == "__main__":
    unittest.main()
