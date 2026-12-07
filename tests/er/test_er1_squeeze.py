"""ER1: plug-in `squeeze` (docs/extension-requests.md)."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import textwerk as tw

CASES = [
    ("example", "  Frische   Äpfel \n\n\n\taus dem  Seeland\n\n", "Frische Äpfel\n\naus dem Seeland\n"),
    ("tabs and spaces", "a \t b\t\tc\n", "a b c\n"),
    ("no final line break", "Brot", "Brot\n"),
    ("leading empty lines", "\n\n  \nKäse\n", "Käse\n"),
    ("lines with only spaces count as empty", "eins\n   \n\t\nzwei\n", "eins\n\nzwei\n"),
    ("already clean", "eins\n\nzwei\n", "eins\n\nzwei\n"),
    ("only whitespace", " \n\t\n\n", ""),
    ("empty", "", ""),
]


class SqueezeTest(tw.ToolTestCase):

    def test_squeeze_is_listed(self):
        self.assertIn("squeeze", tw.plugin_names())

    def test_cases(self):
        for label, given, expected in CASES:
            with self.subTest(case=label):
                source = self.write_input(given)
                out = self.tmp / "squeezed.txt"
                result = tw.run("run", "--input", source, "--output", out, "--plugin", "squeeze")
                self.assertExit(result, 0)
                self.assertEqual(out.read_bytes().decode("utf-8"), expected)

    def test_twice_gives_the_same_result(self):
        source = self.write_input(CASES[0][1])
        result = tw.run("run", "--input", source, "--output", self.out,
                        "--plugin", "squeeze", "--plugin", "squeeze")
        self.assertExit(result, 0)
        self.assertEqual(self.out.read_bytes().decode("utf-8"), CASES[0][2])


if __name__ == "__main__":
    unittest.main()
