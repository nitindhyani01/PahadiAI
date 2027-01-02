"""Exercise the HTTP interface using temporary SQLite data."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from api import app
from vocabulary_db import open_dictionary


class ApiTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        source = Path(temp.name) / "sample.csv"
        db = Path(temp.name) / "sample.sqlite3"
        source.write_text("hindi,kumaoni,review_status\nपानी,one,verified\nपानी,two,\n",
                          encoding="utf-8")
        mock = patch("api.open_dictionary", side_effect=lambda: open_dictionary(source, db))
        self.loader = mock.start()
        self.addCleanup(mock.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_web_interface(self):
        self.assertIn("Hindi to", self.client.get("/").text)
        for asset in ["style.css", "app.js", "hills.svg"]:
            self.assertEqual(self.client.get("/assets/" + asset).status_code, 200)
        for private in ["/processed/vocabulary.csv", "/processed/dictionary.sqlite3", "/api.py"]:
            self.assertEqual(self.client.get(private).status_code, 404)

    def test_health(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok", "entries": 1})

    def test_multiple_translations(self):
        result = self.client.get("/search", params={"q": " पानी "}).json()
        self.assertEqual(result, {"query": "पानी", "suggestions": [], "translations": [
            {"kumaoni": "one", "review_status": "verified"},
            {"kumaoni": "two", "review_status": "unverified"}]})

    def test_typo(self):
        result = self.client.get("/search", params={"q": "पानीी"}).json()
        self.assertEqual(result["translations"], [])
        self.assertEqual(result["suggestions"], ["पानी"])

    def test_unknown(self):
        result = self.client.get("/search", params={"q": "xyz"}).json()
        self.assertEqual(result, {"query": "xyz", "translations": [], "suggestions": []})

    def test_invalid_input(self):
        for params in [{}, {"q": ""}, {"q": "   "}, {"q": "a"*101}]:
            self.assertEqual(self.client.get("/search", params=params).status_code, 422)

    def test_unavailable(self):
        self.loader.side_effect = FileNotFoundError("local path")
        for path in ["/health", "/search?q=test"]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 503)
            self.assertNotIn("local path", response.text)
