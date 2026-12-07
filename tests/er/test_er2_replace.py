"""ER2: plug-in `replace` with parameters (docs/extension-requests.md)."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import textwerk as tw

TEXT = "Mit der Frischwerk-Karte sammeln Sie Punkte. Die Frischwerk-Karte ist gratis.\n"


class ReplaceTest(tw.ToolTestCase):

    def replace(self, *extra, text=TEXT):
        source = self.write_input(text)
        return tw.run("run", "--input", source, "--output", self.out, *extra)

    def output(self):
        return self.out.read_bytes().decode("utf-8")

    def test_replace_is_listed(self):
        self.assertIn("replace", tw.plugin_names())

    def test_replaces_every_occurrence(self):
        result = self.replace("--plugin", "replace", "--set", "replace.find=Frischwerk-Karte",
                              "--set", "replace.with=Frischwerk Plus")
        self.assertExit(result, 0)
        self.assertEqual(self.output(), TEXT.replace("Frischwerk-Karte", "Frischwerk Plus"))

    def test_with_is_optional(self):
        result = self.replace("--plugin", "replace", "--set", "replace.find= gratis")
        self.assertExit(result, 0)
        self.assertEqual(self.output(), TEXT.replace(" gratis", ""))

    def test_case_sensitive(self):
        result = self.replace("--plugin", "replace", "--set", "replace.find=frischwerk",
                              "--set", "replace.with=X")
        self.assertExit(result, 0)
        self.assertEqual(self.output(), TEXT)

    def test_value_may_contain_equals_and_dots(self):
        result = self.replace("--plugin", "replace", "--set", "replace.find=a=b.c",
                              "--set", "replace.with=x.y=z", text="1 a=b.c 2\n")
        self.assertExit(result, 0)
        self.assertEqual(self.output(), "1 x.y=z 2\n")

    def test_find_is_not_a_pattern(self):
        result = self.replace("--plugin", "replace", "--set", "replace.find=.",
                              "--set", "replace.with=!", text="a.b\n")
        self.assertExit(result, 0)
        self.assertEqual(self.output(), "a!b\n")

    def assertParameterError(self, result, *needles):
        self.assertExit(result, 5)
        self.assertUserMessage(result, *needles)
        self.assertFalse(self.out.exists(), "output must not be created on error")

    def test_missing_required_parameter(self):
        self.assertParameterError(self.replace("--plugin", "replace"), "replace", "find")

    def test_empty_required_parameter(self):
        self.assertParameterError(
            self.replace("--plugin", "replace", "--set", "replace.find="), "replace", "find")

    def test_unknown_parameter(self):
        self.assertParameterError(
            self.replace("--plugin", "replace", "--set", "replace.find=a",
                         "--set", "replace.colour=red"), "replace", "colour")

    def test_set_for_a_plugin_that_is_not_applied(self):
        self.assertParameterError(self.replace("--set", "replace.find=a"), "replace")

    def test_malformed_set(self):
        self.assertParameterError(
            self.replace("--plugin", "replace", "--set", "replace.find=a", "--set", "nonsense"))

    def test_plugins_without_parameters_still_work(self):
        result = self.replace("--plugin", "squeeze", "--plugin", "replace",
                              "--set", "replace.find=Äpfel", "--set", "replace.with=Birnen",
                              text="Frische   Äpfel\n")
        self.assertExit(result, 0)
        self.assertEqual(self.output(), "Frische Birnen\n")


if __name__ == "__main__":
    unittest.main()
