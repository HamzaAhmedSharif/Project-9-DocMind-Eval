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
    (r"85% headroom", "oracle is a coverability bound, not headroom (Claude 2026-12-24)"),
    (r"headroom of 85", "oracle is a coverability bound, not headroom"),
    (r"cut sentences explain the gap", "gap statements carry fragment/spurious split (A6)"),
    (r"q-bearing", "bearing never labels a hit@10 number (A6.3)"),
]
ORACLE_POOL_SENTENCE = "pool@100 = 0.345"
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
    for path in [ROOT / "README.md", ROOT / "docs" / "FACTS.md"]:
        text = path.read_text(encoding="utf-8")
        for para in re.split(r"\n\s*\n", text):
            if re.search(r"oracle", para, re.IGNORECASE) and ORACLE_POOL_SENTENCE not in para:
                problems.append(
                    f"{path.name}: oracle mention without pool@100 = 0.345 sentence in same paragraph"
                )
    for path in [ROOT / "README.md", ROOT / "docs" / "FACTS.md"]:
        text = path.read_text(encoding="utf-8")
        for para in re.split(r"\n\s*\n", text):
            if re.search(r"HY4c|gap 0\.0(785|791|639|633)", para) and not (
                "fragment" in para.lower() and "spurious" in para.lower()
            ):
                problems.append(f"{path.name}: gap statement without fragment/spurious split")
    for needle in ("sealed pool", "deep-fused pool"):
        if needle not in facts.lower():
            problems.append(f"FACTS.md: missing pool construction: {needle}")
    if problems:
        print("CLAIMS CHECK FAILED")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("claims check clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
