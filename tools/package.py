"""Package only explicit agent files; never include credentials or project data."""

import hashlib
import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "agent"
OUTPUT = ROOT / "artifacts/baseline.tar.gz"


def package() -> None:
    deck = [int(x) for x in (SOURCE / "deck.csv").read_text().splitlines() if x.strip()]
    if len(deck) != 60:
        raise ValueError("Expected 60 card IDs")
    compile((SOURCE / "main.py").read_text(), "main.py", "exec")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(OUTPUT, "w:gz") as archive:
        for name in ("main.py", "deck.csv"):
            archive.add(SOURCE / name, arcname=name)
    with tarfile.open(OUTPUT, "r:gz") as archive:
        if set(archive.getnames()) != {"main.py", "deck.csv"}:
            raise ValueError("Unexpected archive contents")
    metadata = {
        "artifact": OUTPUT.name,
        "sha256": hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
        "bytes": OUTPUT.stat().st_size,
        "policy": "random protocol baseline; untrained",
        "submitted": False,
    }
    OUTPUT.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    package()
