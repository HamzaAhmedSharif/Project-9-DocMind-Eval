"""P8 abstention fixtures + AST gate (Addendum A7).

Fixtures are Project-8-DocMind-FineTune tests/test_metrics.py
test_abstention_primary verbatim. They were first run against
the function P9 scoring actually called (frozen P7
is_abstention) and failed: the exact refusal sentence was not
counted as an abstention. Scoring now calls the vendored
evaluation.abstention.is_abstention_primary; the AST gate
bans the P7 matcher symbols in every scoring path.
"""

import ast
from pathlib import Path

from evaluation.abstention import NO_EVIDENCE_ANSWER, is_abstention_primary

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = [
    (NO_EVIDENCE_ANSWER, True),
    ("The model is not large but it is fast [c1].", False),
    ("There is no evidence for that claim.", True),
    ("There is no evidence for that claim. The model uses 8 heads [c1].", False),
]
BANNED = {"is_abstention", "ABSTAIN_PATTERNS"}


def test_abstention_primary_fixtures():
    for output, expected in FIXTURES:
        assert is_abstention_primary(output) is expected, output


def test_no_banned_matcher_in_scoring_paths():
    offenders = []
    for path in sorted((ROOT / "scripts").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr in BANNED:
                offenders.append(f"{path.name}:{node.lineno} attribute {node.attr}")
            elif isinstance(node, ast.Name) and node.id in BANNED:
                offenders.append(f"{path.name}:{node.lineno} name {node.id}")
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                for alias in node.names:
                    if alias.name.split(".")[-1] in BANNED:
                        offenders.append(f"{path.name}:{node.lineno} import {alias.name}")
    assert offenders == [], offenders
