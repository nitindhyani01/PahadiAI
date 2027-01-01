"""SQLite tests use temporary sample rows, never the learner's dictionary."""
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from vocabulary_db import Dictionary, open_dictionary, rebuild


class StorageTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.csv = Path(folder.name) / "input.csv"
        self.db = Path(folder.name) / "test.sqlite3"
        self.csv.write_text("hindi,kumaoni,review_status\n पानी ,one,verified\nपानी,two,\n",
                            encoding="utf-8-sig")

    def test_build_and_use_without_csv(self):
        with closing(open_dictionary(self.csv, self.db)) as index:
            self.assertEqual(len(index), 1)
            self.assertEqual(list(index), ["पानी"])
        self.csv.unlink()
        with closing(open_dictionary(self.csv, self.db)) as index:
            self.assertEqual(index.get(" पानी "), [("one", "verified"), ("two", "unverified")])
            self.assertEqual(index.get("unknown", []), [])

    def test_repeated_refresh(self):
        for _ in range(2):
            self.assertEqual(rebuild(self.csv, self.db), 2)

    def test_restore_after_incomplete_import(self):
        rebuild(self.csv, self.db)
        self.csv.write_text("hindi,kumaoni\na,b\nc,\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            rebuild(self.csv, self.db)
        with closing(Dictionary(self.db)) as index:
            self.assertEqual(list(index), ["पानी"])

    def test_duplicate_pair_rolls_back(self):
        rebuild(self.csv, self.db)
        self.csv.write_text("hindi,kumaoni\na,b\na,b\n", encoding="utf-8")
        with self.assertRaises(sqlite3.IntegrityError):
            rebuild(self.csv, self.db)
        with closing(Dictionary(self.db)) as index:
            self.assertEqual(len(index.get("पानी")), 2)


if __name__ == "__main__":
    unittest.main()
