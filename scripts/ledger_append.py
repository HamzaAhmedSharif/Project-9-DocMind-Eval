"""Append a schema-2 hash-chained entry to reports/ledger.jsonl.

Usage: python scripts/ledger_append.py MILESTONE FILE [NOTE]
The file must exist; its sha256 is sealed in the entry.
"""

import hashlib
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("ledger_check", ROOT / "scripts" / "ledger_check.py")
ledger_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ledger_check)


def append(milestone, rel_file, note="", version="", supersedes=""):
    ledger = ROOT / "reports" / "ledger.jsonl"
    lines = [ln for ln in ledger.read_text(encoding="utf-8").splitlines() if ln.strip()]
    last = json.loads(lines[-1])
    prev = last.get("entry_hash") or hashlib.sha256(lines[-1].encode("utf-8")).hexdigest()
    target = ROOT / rel_file
    row = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "milestone": milestone,
        "file": rel_file,
        "sha256": ledger_check.canonical_hash(target, rel_file),
        "schema": 2,
        "prev_hash": prev,
    }
    if note:
        row["note"] = note
    if version:
        row["version"] = version
    if supersedes:
        row["supersedes"] = supersedes
    row["entry_hash"] = ledger_check.entry_hash(row)
    tmp = ledger.with_suffix(".jsonl.tmp")
    tmp.write_text(
        "\n".join(lines + [json.dumps(row, ensure_ascii=False)]) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    tmp.replace(ledger)
    check = [ln for ln in ledger.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert json.loads(check[-1])["entry_hash"] == row["entry_hash"], (
        "ledger post-write verify failed"
    )
    return row


if __name__ == "__main__":
    print(append(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ""))
