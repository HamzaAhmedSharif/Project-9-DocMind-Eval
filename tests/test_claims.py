import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_claims_check_clean():
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_claims.py")],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
