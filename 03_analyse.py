"""Step 3. Analyse without editing the raw data."""
import json
from collections import Counter, defaultdict
from pathlib import Path
from itertools import combinations

folder = Path(__file__).parent / "raw"
pairs = Counter()             # How often does each pair appear?
categories = Counter()
scores = Counter()
by_split = {}
variants = defaultdict(set)   # One Hindi input may have several translations.
missing = 0
total = 0

for split in ["train", "dev", "test"]:
    unique = set()            # A set keeps each value only once.
    count = 0
    with (folder / f"{split}.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            count += 1
            translation = row.get("translation") or {}
            hindi = (translation.get("hi") or "").strip()
            kumaoni = (translation.get("kum") or "").strip()
            if not hindi or not kumaoni:
                missing += 1
                continue

            pair = (hindi, kumaoni)
            unique.add(pair)
            pairs[pair] += 1
            variants[hindi].add(kumaoni)
            categories[row.get("category")] += 1
            scores[row.get("confidence")] += 1

    total += count
    by_split[split] = unique
    print(split, count, "rows,", len(unique), "distinct complete pairs")

print("Total rows:", total)
print("Missing either text:", missing)
print("Distinct complete pairs:", len(pairs))
print("Extra copies of pairs:", sum(pairs.values()) - len(pairs))
print("Identical Hindi and Kumaoni strings:", sum(h == k for h, k in pairs))
print("Most common categories:", categories.most_common(5))
print("Confidence values and counts:", scores.most_common())

# Overlap could make an evaluation look better than it really is.
for a, b in combinations(by_split, 2):
    overlap = by_split[a] & by_split[b]
    print(a, "and", b, "share", len(overlap), "pairs")

# Multiple answers are candidates for review, not automatic errors.
review = [h for h in variants if len(variants[h]) > 1]
print("Hindi inputs with multiple answers:", len(review))
for h in sorted(review, key=len)[:5]:
    print(h, "->", sorted(variants[h]))
