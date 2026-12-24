import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "ledger_check.py"


def run_ledger(tmp_path, rows, files=None):
    reports = tmp_path / "reports"
    reports.mkdir(exist_ok=True)
    for name, content in (files or {}).items():
        (tmp_path / name).write_text(content, encoding="utf-8")
    ledger = reports / "ledger.jsonl"
    ledger.write_text(
        "".join((r if isinstance(r, str) else json.dumps(r)) + "\n" for r in rows),
        encoding="utf-8",
    )
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(ledger)], capture_output=True, text=True, check=False
    )


def good_row(content="x"):
    return {
        "ts": "2026-12-24T00:00:00+00:00",
        "milestone": "T",
        "file": "data.txt",
        "sha256": hashlib.sha256(content.encode()).hexdigest(),
    }


def test_valid_legacy_row_passes(tmp_path):
    result = run_ledger(tmp_path, [good_row()], {"data.txt": "x"})
    assert result.returncode == 0, result.stdout


def test_malformed_rows_fail(tmp_path):
    cases = [
        ["not json"],
        [{k: v for k, v in good_row().items() if k != "sha256"}],
        [{**good_row(), "sha256": "zz"}],
        [{**good_row(), "bogus": 1}],
        [{**good_row(), "ts": "yesterday"}],
        [good_row(), good_row()],
    ]
    for rows in cases:
        result = run_ledger(tmp_path, rows, {"data.txt": "x"})
        assert result.returncode == 1, rows


def test_hash_mismatch_and_missing_file_fail(tmp_path):
    assert run_ledger(tmp_path, [good_row()], {"data.txt": "y"}).returncode == 1
    assert run_ledger(tmp_path, [good_row()]).returncode == 1
