"""Copy downloaded competition runtime assets into the local project layout."""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def prepare() -> None:
    candidates = [
        ROOT / "data/raw/sample_submission/sample_submission/sample_submission",
        ROOT / "data/sample_submission/sample_submission/sample_submission",
    ]
    sample = next((path for path in candidates if (path / "cg/api.py").is_file()), None)
    if sample is None:
        raise FileNotFoundError("Download and extract the official competition data into data/raw first")
    runtime = ROOT / "sdk/cg"
    runtime.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(sample / "cg", runtime, dirs_exist_ok=True)
    deck = ROOT / "agent/deck.csv"
    if not deck.exists():
        shutil.copy2(sample / "deck.csv", deck)
    cards = [int(line.strip()) for line in deck.read_text().splitlines() if line.strip()]
    if len(cards) != 60:
        raise ValueError("Local deck.csv must contain exactly 60 card IDs")
    print("Local runtime ready: sdk/cg; existing deck preserved")


if __name__ == "__main__":
    prepare()
