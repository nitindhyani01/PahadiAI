"""Step 2. Inspect one record before writing any counting logic."""
import json
from pathlib import Path

file = Path(__file__).parent / "raw" / "train.jsonl"
with file.open(encoding="utf-8") as stream:
    line = stream.readline()  # One line of text
    row = json.loads(line)    # Convert text into a Python dictionary

print(json.dumps(row, ensure_ascii=False, indent=2))
print("Hindi:", row["translation"]["hi"])
print("Kumaoni:", row["translation"]["kum"])

# Exercise: print the category and confidence on two new lines.
