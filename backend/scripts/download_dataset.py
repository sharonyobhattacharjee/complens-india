#!/usr/bin/env python3
"""Download the CC BY-NC 4.0 India salary benchmark sample from Hugging Face."""
from pathlib import Path
import hashlib
import requests

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data" / "raw" / "india_salary_benchmarks_2026_sample.csv"
URL = (
    "https://huggingface.co/datasets/HarshitKZ/india-salary-benchmarks-2026/"
    "resolve/main/india_salary_benchmarks_2026_sample.csv"
)


def main() -> None:
    DEST.parent.mkdir(parents=True, exist_ok=True)
    print("Downloading India Salary Data 2026 sample (about 2 MB)…")
    print("Dataset licence: CC BY-NC 4.0 — non-commercial use only.")
    with requests.get(URL, stream=True, timeout=(20, 120), allow_redirects=True) as response:
        response.raise_for_status()
        digest = hashlib.sha256()
        total = 0
        with DEST.open("wb") as output:
            for chunk in response.iter_content(chunk_size=1024 * 256):
                if not chunk:
                    continue
                output.write(chunk)
                digest.update(chunk)
                total += len(chunk)
    if total < 100_000:
        DEST.unlink(missing_ok=True)
        raise RuntimeError("Downloaded file is unexpectedly small; no dataset was retained.")
    print(f"Saved: {DEST}")
    print(f"Bytes: {total:,}")
    print(f"SHA-256: {digest.hexdigest()}")
    print("Next: python backend/scripts/train.py")


if __name__ == "__main__":
    main()
