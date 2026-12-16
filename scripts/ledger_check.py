"""Fail if a ledger run lacks hashes or a rung has an
unlabelled second version (plan E0.5 / risk R10)."""
import json
import sys
from pathlib import Path

REQUIRED = {"run_id", "rung", "arm", "set", "code_hash",
            "config_hash", "output_hash", "utc"}


def main() -> int:
    path = Path("reports/ledger.jsonl")
    seen = {}
    problems = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        missing = REQUIRED - row.keys()
        if missing:
            problems.append(f"line {i}: missing {sorted(missing)}")
        key = (row.get("rung"), row.get("arm"), row.get("set"))
        if key in seen and seen[key] != row.get("output_hash") \
                and not row.get("version"):
            problems.append(f"line {i}: unlabelled second version of {key}")
        seen.setdefault(key, row.get("output_hash"))
    for p in problems:
        print("ledger:", p)
    print("ledger check clean" if not problems else "ledger check FAILED")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
