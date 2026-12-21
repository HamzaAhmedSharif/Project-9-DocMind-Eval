"""Claims check: FACTS.md is the single source of truth.

Fails (exit 1) when:
- a forbidden phrase appears in README/docs (outside FACTS.md's
  own forbidden-claims section), or
- README claims P9 results while FACTS.md records none.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = [
    (r"4/4 abstention", "superseded P6/P7 abstention claim (corrected: P7 3/4, P6 0/4)"),
    (r"contamination-free", "say post-cutoff instead"),
    (r"92\.3%", "recall figure requires its post-hoc-tuning caveat"),
    (
        r"reranking (improves|boosts|raises).*Project 9|Project 9.*reranking (improves|boosts)",
        "reranking is credited to P7, never re-claimed by P9",
    ),
]
RESULT_CLAIM = re.compile(r"recall@10\s*(of|is|=|:)?\s*0\.\d+", re.IGNORECASE)


def main() -> int:
    facts = (ROOT / "docs" / "FACTS.md").read_text(encoding="utf-8")
    has_results = "None yet" not in facts.split("## P9 results", 1)[-1]
    problems = []
    for path in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        if path.name == "FACTS.md":
            continue
        text = path.read_text(encoding="utf-8")
        for pattern, why in FORBIDDEN:
            if re.search(pattern, text, re.IGNORECASE):
                problems.append(f"{path.name}: forbidden claim /{pattern}/ — {why}")
        if not has_results and RESULT_CLAIM.search(text):
            problems.append(
                f"{path.name}: numeric recall@10 claim before any sealed P9 result exists"
            )
    if problems:
        print("CLAIMS CHECK FAILED")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("claims check clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
