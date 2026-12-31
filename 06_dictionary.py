"""Look up Hindi words in the local Kumaoni vocabulary. Run 05_clean.py first."""
import csv
import sys
import unicodedata
from difflib import get_close_matches
from pathlib import Path

VOCABULARY = Path(__file__).resolve().parent / "processed" / "vocabulary.csv"


def normalize(text):
    # Use the same Unicode and spacing rules for stored words and user input.
    return " ".join(unicodedata.normalize("NFC", text).split())


def load_dictionary(path):
    # Read once. A list preserves alternative translations for the same Hindi word.
    index = {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = csv.DictReader(file)
        if not {"hindi", "kumaoni"}.issubset(rows.fieldnames or []):
            raise ValueError("Expected hindi and kumaoni columns.")
        for row in rows:
            hindi = normalize(row["hindi"] or "")
            kumaoni = normalize(row["kumaoni"] or "")
            if not hindi or not kumaoni:
                continue
            status = (row.get("review_status") or "").strip() or "unverified"
            index.setdefault(hindi, []).append((kumaoni, status))
    if not index:
        raise ValueError("No usable translation pairs found.")
    return index


def lookup(index, query):
    # A missing key returns an empty list instead of raising KeyError.
    return index.get(normalize(query), [])


def suggest(index, query):
    """Suggest similar Hindi spellings only when exact lookup fails."""
    word = normalize(query)
    if word in index or len(word) < 3 or len(word) > 100:
        return []
    if not any("\u0904" <= char <= "\u0939" for char in word):
        return []
    # Compare spellings, not meanings. Longer phrases need a closer match.
    cutoff = 0.75 if len(word) <= 5 else 0.82
    return get_close_matches(word, sorted(index), n=3, cutoff=cutoff)


def show_result(index, query):
    word = normalize(query)
    if not word:
        print("Enter a Hindi word or phrase in Devanagari.")
        return
    results = lookup(index, word)
    if not results:
        print(f"No exact match for {word}.")
        options = suggest(index, word)
        if options:
            print("Did you mean " + " / ".join(options) + "?")
            print("Enter the intended spelling to look it up.")
        else:
            print("Try another Hindi word in Devanagari.")
    for translation, status in results:
        print(f"{word} -> {translation} [{status}]")


def main():
    try:
        index = load_dictionary(VOCABULARY)
    except (OSError, ValueError, csv.Error) as error:
        print(f"Could not load vocabulary: {error}", file=sys.stderr)
        print("Run 01_download.py and 05_clean.py to build the vocabulary.", file=sys.stderr)
        return 1

    # Accept a query on the command line or keep prompting for new words.
    if len(sys.argv) > 1:
        show_result(index, " ".join(sys.argv[1:]))
        return 0

    print(f"PahadiAI | Hindi to Kumaoni | {len(index)} entries")
    print("Search in Devanagari. Try पानी or गाँव. Type exit to quit.")
    while True:
        try:
            query = input("Hindi > ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if query.strip().lower() in {"exit", "quit"}:
            break
        show_result(index, query)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
