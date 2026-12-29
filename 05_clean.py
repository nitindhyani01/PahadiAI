"""Run python 05_clean.py after 01_download.py. Optionally pass a training JSONL path."""
import sys
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

root = Path(__file__).resolve().parent
languages = ["hindi", "kumaoni"]


def clean(raw):
    df = pd.json_normalize(raw.to_dict("records")).rename(
        columns={"translation.hi": "hindi", "translation.kum": "kumaoni"}
    )
    df["source_row"] = df.index + 1
    print("Training rows:", len(df))
    print("Missing fields before cleaning:")
    print(df[languages + ["category", "confidence"]].isna().sum())

    # Keep spelling and punctuation. NFC standardises equivalent Unicode sequences.
    original = df[languages].copy()
    for col in languages:
        df[col] = (df[col].astype("string").str.normalize("NFC")
                   .str.replace(r"\s+", " ", regex=True).str.strip())
    incomplete = df[languages].fillna("").eq("").any(axis=1)
    print("Missing or blank pairs:", incomplete.sum())
    print("Rows with text changes:", df[languages].ne(original).any(axis=1).sum())
    valid = df.loc[~incomplete].copy()
    print("Repeated pairs across categories:", valid.duplicated(languages).sum())

    # Filter first so a phrase with the same text cannot displace a word entry.
    words = valid.loc[valid["category"] == "word"].copy()
    print("Duplicate word pairs:", words.duplicated(languages).sum())
    words = words.drop_duplicates(languages).copy()
    words["multiword"] = words["hindi"].str.contains(" ") | words["kumaoni"].str.contains(" ")
    words["review_status"] = "unverified"
    print("Vocabulary rows:", len(words))
    print("Multiple words on either side:", words["multiword"].sum())
    print("Vocabulary scoring at least 0.9:", words["confidence"].ge(0.9).sum())
    return valid, words


def plot_categories(valid, path):
    counts = valid["category"].fillna("unlabelled").value_counts().sort_values()
    fig = Figure(figsize=(9, 6), facecolor="#f8f7f1")
    ax = fig.add_axes([.26, .12, .65, .73], facecolor="#f8f7f1")
    bars = ax.barh(counts.index, counts, height=.64,
                   color=["#b34b28" if c == "word" else "#20625e" for c in counts.index])
    ax.bar_label(bars, padding=6, fontsize=10)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8)
    ax.set_xticks([])
    fig.text(.05, .92, "Hindi–Kumaoni training data", fontsize=19, weight="bold")
    fig.text(.05, .865, f"{len(valid):,} complete pairs by source category", fontsize=12)
    fig.text(.05, .045, "PahadiAI    /    Source: swapedoc, Hindi–Kumaoni Parallel Corpus, train.jsonl", fontsize=9)
    fig.savefig(path, dpi=150)


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "raw" / "train.jsonl"
    data = pd.read_json(source, lines=True, encoding="utf-8")
    valid, words = clean(data)
    output = root / "processed"
    output.mkdir(exist_ok=True)
    columns = languages + ["confidence", "category", "source_row", "multiword", "review_status"]
    words[columns].to_csv(output / "vocabulary.csv", index=False, encoding="utf-8-sig")
    plot_categories(valid, output / "categories.png")
    print("Saved files in", output)
