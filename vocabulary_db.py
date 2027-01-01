"""Local SQLite storage. Run python vocabulary_db.py to refresh from the cleaned CSV."""
import csv
import sqlite3
import unicodedata
from contextlib import closing
from pathlib import Path

DATA = Path(__file__).resolve().parent / "processed"
VOCABULARY = DATA / "vocabulary.csv"
DATABASE = DATA / "dictionary.sqlite3"


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


def rebuild(source=VOCABULARY, database=DATABASE):
    """Replace the generated dictionary in one transaction, or keep the previous copy."""
    with source.open(encoding="utf-8-sig", newline="") as file, closing(sqlite3.connect(database)) as db:
        rows = csv.DictReader(file)
        if not {"hindi", "kumaoni"}.issubset(rows.fieldnames or []):
            raise ValueError("Expected hindi and kumaoni columns.")
        with db:
            db.execute("BEGIN")
            db.execute("""CREATE TABLE IF NOT EXISTS vocabulary (
                hindi TEXT NOT NULL,
                kumaoni TEXT NOT NULL,
                review_status TEXT NOT NULL,
                source_row INTEGER,
                PRIMARY KEY (hindi, kumaoni)
            )""")
            db.execute("DELETE FROM vocabulary")
            for row in rows:
                hindi = normalize(row["hindi"] or "")
                kumaoni = normalize(row["kumaoni"] or "")
                if not hindi or not kumaoni:
                    raise ValueError(f"Missing translation on CSV line {rows.line_num}")
                status = (row.get("review_status") or "").strip() or "unverified"
                db.execute("INSERT INTO vocabulary VALUES (?, ?, ?, ?)",
                           (hindi, kumaoni, status, row.get("source_row") or None))
            count = db.execute("SELECT COUNT(*) FROM vocabulary").fetchone()[0]
            if not count:
                raise ValueError("The vocabulary file is empty.")
    return count


class Dictionary:
    """Query exact matches in SQLite and use only Hindi keys for spelling suggestions."""
    def __init__(self, database=DATABASE):
        self.db = sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)

    def close(self):
        self.db.close()

    def get(self, word, default=None):
        rows = self.db.execute(
            "SELECT kumaoni, review_status FROM vocabulary WHERE hindi = ? ORDER BY rowid",
            (normalize(word),)
        ).fetchall()
        return rows or default

    def __iter__(self):
        return (row[0] for row in self.db.execute("SELECT DISTINCT hindi FROM vocabulary"))

    def __contains__(self, word):
        return bool(self.get(word))

    def __len__(self):
        return self.db.execute("SELECT COUNT(DISTINCT hindi) FROM vocabulary").fetchone()[0]


def open_dictionary(source=VOCABULARY, database=DATABASE):
    if source.exists() and (not database.exists() or source.stat().st_mtime_ns > database.stat().st_mtime_ns):
        rebuild(source, database)
    if not database.exists():
        raise FileNotFoundError("Run 01_download.py and 05_clean.py to build the vocabulary.")
    return Dictionary(database)


if __name__ == "__main__":
    print("Translation pairs imported:", rebuild())
