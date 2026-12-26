"""Claims check: FACTS.md is the single source of truth.

Scope (extended P0 gate 7): forbidden phrases are scanned in
README.md, ERRATA.md, docs/*.md (including FACTS.md outside its
own forbidden-claims section) and reports/*.md. Lines that quote
a phrase to ban/supersede it (ban, forbidden, superseded, dagger)
are allowlisted. Oracle/gap paragraph rules apply to README +
FACTS; reports mentioning oracle must carry the pool sentence
at file level.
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
    (r"(beats|outperforms) (the )?(published|leaderboard)", "no beats/outperforms published (A11)"),
    (
        r"FT is the best model|fine-tuned (model )?is the best",
        "FT exploratory, QASPER-train style reward (A11)",
    ),
    (r"P8 confirmed|Project 8 confirmed", "refuted P8 hypotheses stay refuted (A11)"),
    (r"tight (confidence intervals|CIs)", "state the interval, do not call it tight"),
    (r"q-bearing", "bearing never labels a hit@10 number (A6.3); say question-unit bearing"),
]
ORACLE_POOL_SENTENCE = "pool@100 = 0.345"
RESULT_CLAIM = re.compile(r"recall@10\s*(of|is|=|:)?\s*0\.\d+", re.IGNORECASE)
ALLOWLIST = re.compile(
    r"ban|forbidden|superseded|never re-claimed|appears in|\\u2020", re.IGNORECASE
)


def scanned_files():
    files = [ROOT / "README.md", ROOT / "ERRATA.md"]
    files += sorted((ROOT / "docs").glob("*.md"))
    files += sorted((ROOT / "reports").glob("*.md"))
    return [f for f in files if f.is_file()]


def main() -> int:
    facts = (ROOT / "docs" / "FACTS.md").read_text(encoding="utf-8")
    has_results = "None yet" not in facts.split("## P9 results", 1)[-1]
    problems = []
    for path in scanned_files():
        text = path.read_text(encoding="utf-8")
        if path.name == "FACTS.md":
            text = text.split("## Forbidden claims", 1)[0]
        for line in text.splitlines():
            if ALLOWLIST.search(line):
                continue
            for pattern, why in FORBIDDEN:
                if re.search(pattern, line, re.IGNORECASE):
                    problems.append(
                        f"{path.name}: forbidden claim /{pattern}/ — {why}: {line.strip()[:80]}"
                    )
        if not has_results and RESULT_CLAIM.search(text):
            problems.append(
                f"{path.name}: numeric recall@10 claim before any sealed P9 result exists"
            )
        if (
            path.parent.name == "reports"
            and re.search(r"oracle", text, re.IGNORECASE)
            and ORACLE_POOL_SENTENCE not in text
        ):
            problems.append(f"{path.name}: oracle mention without pool@100 = 0.345 in file")
    for path in [ROOT / "README.md", ROOT / "docs" / "FACTS.md"]:
        text = path.read_text(encoding="utf-8")
        for para in re.split(r"\n\s*\n", text):
            if re.search(r"oracle", para, re.IGNORECASE) and ORACLE_POOL_SENTENCE not in para:
                problems.append(
                    f"{path.name}: oracle mention without pool@100 = 0.345 sentence in same paragraph"
                )
            if re.search(r"HY4c|gap 0\.0(785|791|639|633)", para) and not (
                "fragment" in para.lower() and "spurious" in para.lower()
            ):
                problems.append(f"{path.name}: gap statement without fragment/spurious split")

    # Cold-read gates (2026-12-26): README + docs only; sealed
    # reports are historical record and not rewritten.
    for path in [ROOT / "README.md"] + sorted((ROOT / "docs").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        if path.name == "FACTS.md":
            text = text.split("## Forbidden claims", 1)[0]
        for para in re.split(r"\n\s*\n", text):
            if re.search(r"53(/85)?\s*(\u2192|->|to)\s*77", para) and not re.search(
                r"Project 7\.3|P7\.3", para
            ):
                problems.append(f"{path.name}: 53-to-77 delta without Project 7.3 credit")
            if re.search(r"binding constraint", para, re.IGNORECASE) and not re.search(
                r"24-paper|HOLD|corpus|QASPER|414", para
            ):
                problems.append(f"{path.name}: binding constraint without corpus-size qualifier")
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
