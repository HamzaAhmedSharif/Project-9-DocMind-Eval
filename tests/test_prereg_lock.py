import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_prereg_hash_locked():
    text = (ROOT / "evaluation/PREREG.md").read_text(encoding="utf-8")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest().upper()
    locked = json.loads((ROOT / "evaluation/prereg.json")
                        .read_text(encoding="utf-8"))
    assert digest == locked["prereg_md_sha256"], (
        "PREREG.md edited after lock; changes go in dated addenda")
