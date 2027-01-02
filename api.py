"""Run python -m uvicorn api:app and open http://127.0.0.1:8000/."""
import csv
import sqlite3
from contextlib import closing, contextmanager

from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from dictionary_search import lookup, suggest
from vocabulary_db import normalize, open_dictionary

app = FastAPI(
    title="PahadiAI Dictionary",
    description="Look up Hindi words in Devanagari. Check review_status before using a translation.",
    version="0.1.0",
)


class Translation(BaseModel):
    kumaoni: str
    review_status: str


class SearchResult(BaseModel):
    query: str
    translations: list[Translation]
    suggestions: list[str]


@contextmanager
def dictionary():
    # Create and close the SQLite connection in the same request thread.
    try:
        with closing(open_dictionary()) as index:
            yield index
    except (OSError, ValueError, sqlite3.Error, csv.Error) as error:
        raise HTTPException(503, "Dictionary unavailable. Check the local vocabulary files.") from error


@app.get("/health")
def health():
    """Check that the local database can be read."""
    with dictionary() as index:
        return {"status": "ok", "entries": len(index)}


@app.get("/search")
def search(q: str = Query(min_length=1, max_length=100, examples=["पानी"])) -> SearchResult:
    """Return exact translations or suggest spellings for the learner to choose."""
    word = normalize(q)
    if not word:
        raise HTTPException(422, "Enter a Hindi word or phrase.")
    with dictionary() as index:
        matches = lookup(index, word)
        return SearchResult(
            query=word,
            translations=[Translation(kumaoni=text, review_status=status) for text, status in matches],
            suggestions=[] if matches else suggest(index, word),
        )

# Expose only the web assets. The vocabulary and SQLite files stay outside this folder.

WEB = Path(__file__).resolve().parent / "web"
app.mount("/assets", StaticFiles(directory=WEB), name="assets")


@app.get("/", include_in_schema=False)
def homepage():
    return FileResponse(WEB / "index.html")
