"""Search rules shared by the terminal and web API."""
from difflib import get_close_matches

from vocabulary_db import normalize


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
