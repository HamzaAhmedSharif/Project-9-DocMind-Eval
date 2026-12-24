"""Validate reports/ledger.jsonl (append-only seal ledger).

Two row schemas are accepted, nothing else:
- legacy (schema absent): ts, milestone, file, sha256 required;
  optional rung, set, summary, n_generations, version, note.
- schema 2: legacy fields plus schema=2, prev_hash, entry_hash,
  where entry_hash = sha256(prev_hash + canonical JSON of the row
  without entry_hash) and prev_hash chains to the previous row
  (its entry_hash, or sha256 of its raw line for a legacy row).

Checks (fail closed): every line parses as a JSON object with
exactly the allowed keys and correct types; sha256/prev_hash/
entry_hash are 64-hex; ts parses as ISO-8601; a repeated
(milestone, file) needs version or supersedes; the latest row
for each file must match that file's current sha256 (earlier
rows are historical seals superseded by later entries).
"""

import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

HEX64 = re.compile(r"^[0-9a-f]{64}$")
LEGACY_REQUIRED = {"ts", "milestone", "file", "sha256"}
LEGACY_OPTIONAL = {"rung", "set", "summary", "n_generations", "version", "note", "supersedes"}
SCHEMA2_EXTRA = {"schema", "prev_hash", "entry_hash"}


def canonical_hash(target: Path, rel: str) -> str:
    """Hash git-blob bytes: LF-normalized except -text paths
    (*.jsonl, evaluation/frozen/* per .gitattributes), so a
    Windows CRLF checkout and a Linux CI checkout agree."""
    data = target.read_bytes()
    if not (rel.endswith(".jsonl") or rel.startswith("evaluation/frozen/")):
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def entry_hash(row: dict) -> str:
    body = {k: v for k, v in row.items() if k != "entry_hash"}
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256((row["prev_hash"] + canonical).encode("utf-8")).hexdigest()


def check(path: Path) -> list:
    problems = []
    root = path.parent.parent if path.parent.name == "reports" else path.parent
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    rows = []
    for i, line in enumerate(lines, 1):
        try:
            row = json.loads(line)
        except json.JSONDecodeError as ex:
            problems.append(f"line {i}: invalid JSON: {ex}")
            continue
        if not isinstance(row, dict):
            problems.append(f"line {i}: not a JSON object")
            continue
        rows.append((i, line, row))
        schema = row.get("schema")
        if schema is None:
            allowed = LEGACY_REQUIRED | LEGACY_OPTIONAL
        elif schema == 2:
            allowed = LEGACY_REQUIRED | LEGACY_OPTIONAL | SCHEMA2_EXTRA
            for key in SCHEMA2_EXTRA - row.keys():
                problems.append(f"line {i}: schema2 missing {key}")
        else:
            problems.append(f"line {i}: unknown schema {schema!r}")
            allowed = LEGACY_REQUIRED | LEGACY_OPTIONAL | SCHEMA2_EXTRA
        for key in LEGACY_REQUIRED - row.keys():
            problems.append(f"line {i}: missing {key}")
        for key in row.keys() - allowed:
            problems.append(f"line {i}: unknown key {key}")
        for key in ("ts", "milestone", "file"):
            if key in row and not (isinstance(row[key], str) and row[key]):
                problems.append(f"line {i}: {key} must be a non-empty string")
        if "sha256" in row and not (isinstance(row["sha256"], str) and HEX64.match(row["sha256"])):
            problems.append(f"line {i}: sha256 must be 64 lowercase hex")
        if isinstance(row.get("ts"), str):
            try:
                datetime.fromisoformat(row["ts"])
            except ValueError:
                problems.append(f"line {i}: ts is not ISO-8601")
        if "n_generations" in row and not isinstance(row["n_generations"], int):
            problems.append(f"line {i}: n_generations must be int")
    seen = {}
    latest = {}
    prev_raw_hash = None
    prev_entry_hash = None
    for i, line, row in rows:
        key = (row.get("milestone"), row.get("file"))
        if key in seen and not (row.get("version") or row.get("supersedes")):
            problems.append(f"line {i}: unlabelled second version of {key}")
        seen[key] = i
        if isinstance(row.get("file"), str):
            latest[row["file"].replace("\\", "/")] = (i, row)
        if row.get("schema") == 2:
            expected_prev = prev_entry_hash if prev_entry_hash else prev_raw_hash
            if expected_prev is not None and row.get("prev_hash") != expected_prev:
                problems.append(f"line {i}: prev_hash does not chain to previous row")
            for key2 in ("prev_hash", "entry_hash"):
                if not (isinstance(row.get(key2), str) and HEX64.match(row[key2])):
                    problems.append(f"line {i}: {key2} must be 64 lowercase hex")
            if isinstance(row.get("prev_hash"), str) and row.get("entry_hash") != entry_hash(row):
                problems.append(f"line {i}: entry_hash mismatch (row edited after sealing)")
            prev_entry_hash = row.get("entry_hash")
        prev_raw_hash = hashlib.sha256(line.encode("utf-8")).hexdigest()
    for rel, (i, row) in latest.items():
        target = root / rel
        if not target.is_file():
            problems.append(f"line {i}: ledgered file missing: {rel}")
        elif canonical_hash(target, rel) != row.get("sha256"):
            problems.append(f"line {i}: sha256 mismatch for latest entry of {rel}")
    return problems


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("reports/ledger.jsonl")
    if not path.is_file():
        print(f"ledger: file not found: {path}")
        return 1
    problems = check(path)
    for p in problems:
        print("ledger:", p)
    print("ledger check clean" if not problems else "ledger check FAILED")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
