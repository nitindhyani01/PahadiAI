"""Run with python -m unittest test_dictionary.py. No vocabulary download required."""
import io
import runpy
import unittest
from contextlib import redirect_stdout
from pathlib import Path

dictionary = runpy.run_path(str(Path(__file__).with_name("06_dictionary.py")))
lookup = dictionary["lookup"]
suggest = dictionary["suggest"]


class DictionaryTests(unittest.TestCase):
    def setUp(self):
        self.index = {"पानी": [("example", "unverified")], "गाँव": [],
                      "उचित नाम": [], "पेड़": []}

    def test_exact_match_wins(self):
        self.assertEqual(lookup(self.index, " पानी "), self.index["पानी"])
        self.assertEqual(suggest(self.index, "पानी"), [])

    def test_normalization(self):
        self.assertIn(dictionary["normalize"]("पेड़"), self.index)
        self.assertEqual(dictionary["normalize"](" उचित   नाम "), "उचित नाम")

    def test_missing_and_extra_marks(self):
        self.assertIn("गाँव", suggest(self.index, "गाव"))
        self.assertIn("पानी", suggest(self.index, "पानीी"))

    def test_no_guess_for_unrelated_input(self):
        for query in ["", "प", "paani", "123", "क्षत्रिय", "क" * 101]:
            self.assertEqual(suggest(self.index, query), [])

    def test_suggestions_do_not_translate_automatically(self):
        output = io.StringIO()
        with redirect_stdout(output):
            dictionary["show_result"](self.index, "पानीी")
        self.assertIn("पानी?", output.getvalue())
        self.assertNotIn("->", output.getvalue())

    def test_limit(self):
        similar = {word: [] for word in ["काम", "नाम", "राम", "दाम"]}
        self.assertEqual(len(suggest(similar, "कामम")), 1)
        variants = {"पानी" + x: [] for x in "कखगघ"}
        self.assertEqual(len(suggest(variants, "पानी")), 3)


if __name__ == "__main__":
    unittest.main()
