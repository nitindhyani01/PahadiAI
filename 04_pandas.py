import pandas as pd

df = pd.read_json("raw/train.jsonl", lines=True)

df = pd.json_normalize(df.to_dict(orient="records"))

# Rename columns
df = df.rename(columns={
    "translation.hi": "hindi",
    "translation.kum": "kumaoni"
})

# Rearrange columns
df = df[["hindi", "kumaoni", "confidence", "category"]]

# Task 1: First 15 translation pairs
print("\nFirst 15 records")
print(df[["hindi", "kumaoni"]].head(15))

# Task 2: Last 10 confidence scores and categories
print("\nLast 10 records")
print(df[["confidence", "category"]].tail(10))

# Task 3: Random 10 translation pairs
print("\nRandom 10 records")
print(df[["hindi", "kumaoni"]].sample(10, random_state=42))

# Filter vocabulary words
words = df[df["category"] == "word"]

print("\nTotal words:", len(words))

# Filter high-confidence vocabulary
high_confidence = words[words["confidence"] >= 0.9]

print("High-confidence words:", len(high_confidence))