"""Hash verification for frozen evaluation inputs."""

import hashlib
import json
from pathlib import Path

FROZEN_DIR = Path(__file__).parent / "frozen"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def load_provenance() -> dict:
    return json.loads((FROZEN_DIR / "PROVENANCE.json").read_text(encoding="utf-8"))


def verify_frozen_inputs() -> list[str]:
    """Return a list of mismatch descriptions; empty means all hashes match."""
    problems = []
    for entry in load_provenance()["files"]:
        path = FROZEN_DIR / entry["file"]
        if not path.exists():
            problems.append(f"missing: {entry['file']}")
        elif sha256_of(path) != entry["sha256"].upper():
            problems.append(f"hash mismatch: {entry['file']}")
    return problems


def load_hold() -> list[dict]:
    lines = (FROZEN_DIR / "holdout_questions.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def load_manifest() -> dict:
    return json.loads((FROZEN_DIR / "heldout_manifest.json").read_text(encoding="utf-8"))
