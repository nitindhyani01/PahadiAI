"""Run with python 01_download.py. No packages or sign-in required."""
from pathlib import Path
from urllib.request import urlopen
import json

# Pin the version so we can reproduce the analysis even if the author updates it.
version = "444d8f9b2dd4422e7016414fcc6ae6dd613cec15"
base = "https://huggingface.co/datasets/swapedoc/hindi-kumaoni-parallel-corpus"
folder = Path(__file__).parent / "raw"
folder.mkdir(exist_ok=True)

for split in ["train", "dev", "test"]:
    file = folder / f"{split}.jsonl"
    if file.exists():
        print("Already downloaded", file.name)
        continue

    url = f"{base}/resolve/{version}/{file.name}"
    print("Downloading", file.name, flush=True)
    with urlopen(url, timeout=45) as response:
        data = response.read()

    # Make sure the server returned JSON lines before saving the original bytes.
    lines = data.decode("utf-8").splitlines()
    if not lines:
        raise ValueError("Empty download")
    for line in lines:
        json.loads(line)
    file.write_bytes(data)
    print(len(lines), "rows")
