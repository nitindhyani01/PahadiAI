"""Look up Hindi words in the local Kumaoni vocabulary. Run 05_clean.py first."""
import csv
import sys
import sqlite3
from contextlib import closing

from dictionary_search import lookup, suggest
from vocabulary_db import normalize, open_dictionary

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
        with closing(open_dictionary()) as index:
            return search(index)
    except (OSError, ValueError, csv.Error, sqlite3.Error) as error:
        print(f"Could not use dictionary: {error}", file=sys.stderr)
        return 1


def search(index):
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
