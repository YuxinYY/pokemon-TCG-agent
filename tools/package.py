"""Build an explicit submission bundle, including the project policy's imports."""

import argparse
import hashlib
import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SDK_FILES = (
    "__init__.py", "api.py", "game.py", "sim.py", "utils.py",
    "cg.dll", "libcg.so", "libcg-arm64.so", "libcg.dylib",
)


def package(policy: str = "project") -> Path:
    source = ROOT / "agent"
    deck = [int(x) for x in (source / "deck.csv").read_text().splitlines() if x.strip()]
    if len(deck) != 60:
        raise ValueError("Expected 60 card IDs")
    if policy == "project":
        files = [(source / name, name) for name in ("main.py", "policy.py", "linear_policy.py")]
        files.extend((ROOT / "sdk/cg" / name, "cg/" + name) for name in SDK_FILES)
    elif policy == "random":
        files = [(source / "random_policy.py", "main.py")]
    else:
        raise ValueError("Unknown policy")
    files.append((source / "deck.csv", "deck.csv"))
    for path, name in files:
        if not path.is_file():
            raise FileNotFoundError(f"Required submission file is missing: {path}")
        if path.suffix == ".py":
            compile(path.read_text(encoding="utf-8-sig"), name, "exec")
    output = ROOT / f"artifacts/{policy}.tar.gz"
    output.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(output, "w:gz") as archive:
        for path, name in files:
            archive.add(path, arcname=name, recursive=False)
    with tarfile.open(output, "r:gz") as archive:
        if archive.getnames() != [name for _, name in files]:
            raise ValueError("Unexpected archive contents")
    metadata = {
        "artifact": output.name,
        "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
        "bytes": output.stat().st_size,
        "policy": policy,
        "checkpoint_included": False,
        "submitted": False,
        "files": [name for _, name in files],
    }
    output.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metadata, indent=2))
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--policy", choices=("project", "random"), default="project")
    package(parser.parse_args().policy)
