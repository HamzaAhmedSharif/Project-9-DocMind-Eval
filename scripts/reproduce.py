"""Golden recompute of headline FACTS numbers from sealed artifacts.

Usage: python scripts/reproduce.py --check
Exact-compare only; no regeneration, no corpus, no models.
Recomputes: QASPER bearing from sealed trace fact flags,
abstention from sealed generations (P8 primary rule), and
checks HOLD ladder / answered / A4.5 numbers in sealed summary
JSONs against the golden FACTS values below. Ledger hashes are
verified by scripts/ledger_check.py (run in CI alongside).
"""

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = {
    "hold_presence": {"R0": 71, "R1": 76, "R2": 82, "R3": 82},
    "hold_bearing": {"R0": 53, "R1": 62, "R2": 71, "R3": 77},
    "hold_ft_answered": {"R0": 58, "R1": 58, "R2": 63, "R3": 63},
    "hold_base_answered": {"R1": 66, "R3": 69},
    "qasper_bearing": {"R0": 0.106, "R1": 0.1308, "R2": 0.172, "R3": 0.2159},
    "a4_5_answered": {"ft": "73/85", "base": "77/85", "qwen": "80/85"},
    "abstention_e5_ft_hold": "11/12",
    "abstention_e5_base_r3_hold": "5/12",
    "abstention_a4_5": {"ft": "11/12", "base": "9/12", "qwen": "9/12"},
    "a4_6_f1": {"base": [26.87, 26.9], "qwen": [35.97, 35.97], "ft": [44.56, 44.56]},
    "a11_span_rate": {"base": 0.605, "qwen": 0.576, "ft": 0.447},
}


def load_json(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def load_jsonl(rel):
    return [
        json.loads(line)
        for line in (ROOT / rel).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def check() -> list:
    problems = []

    def expect(label, got, want):
        if got != want:
            problems.append(f"{label}: got {got!r}, golden {want!r}")

    e5 = load_json("reports/E5-summary.json")
    for rung in ("R0", "R1", "R2", "R3"):
        entry = e5["rungs"][f"ft_{rung}"]
        expect(f"hold presence {rung}", entry["presence"]["hits"], GOLDEN["hold_presence"][rung])
        expect(f"hold bearing {rung}", entry["bearing"]["hits"], GOLDEN["hold_bearing"][rung])
        expect(f"ft answered {rung}", entry["answered"]["hits"], GOLDEN["hold_ft_answered"][rung])
    for rung in ("R1", "R3"):
        expect(
            f"base answered {rung}",
            e5["rungs"][f"base_{rung}"]["answered"]["hits"],
            GOLDEN["hold_base_answered"][rung],
        )
    # QASPER bearing recomputed from sealed trace fact flags
    # (question-unit: mean over facts within question, then mean).
    for rung in ("R0", "R1", "R2", "R3"):
        rows = load_jsonl(f"evaluation/results/traces_{rung}_qasper.jsonl")
        per_q = [
            sum(f["bearing"] for f in r["facts"]) / len(r["facts"]) for r in rows if r["facts"]
        ]
        expect(
            f"qasper bearing {rung}",
            round(sum(per_q) / len(per_q), 4),
            GOLDEN["qasper_bearing"][rung],
        )
    # Abstention recomputed from sealed generations.
    spec = importlib.util.spec_from_file_location("abst", ROOT / "evaluation" / "abstention.py")
    abstention = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(abstention)
    hold = load_jsonl("evaluation/frozen/holdout_questions.jsonl")
    absent = {r["id"] for r in hold if not r.get("answerable")}
    gens = load_jsonl("evaluation/results/generations_e5.jsonl")
    ft = [g for g in gens if g["arm"] == "ft" and g["rung"] == "R3" and g["set"] == "hold"]
    ft_abs = [g for g in ft if g["qid"] in absent]
    expect(
        "abstention ft R3 hold",
        f"{sum(abstention.is_abstention_primary(g['answer']) for g in ft_abs)}/{len(ft_abs)}",
        GOLDEN["abstention_e5_ft_hold"],
    )
    base = [g for g in gens if g["arm"] == "base" and g["rung"] == "R3" and g["set"] == "hold"]
    base_abs = [g for g in base if g["qid"] in absent]
    expect(
        "abstention base R3 hold",
        f"{sum(abstention.is_abstention_primary(g['answer']) for g in base_abs)}/{len(base_abs)}",
        GOLDEN["abstention_e5_base_r3_hold"],
    )
    a45 = load_json("reports/A4-5-hold-summary.json")
    for arm in ("ft", "base", "qwen"):
        expect(
            f"a4.5 answered {arm}", a45["arms"][arm]["answered_facts"], GOLDEN["a4_5_answered"][arm]
        )
        expect(
            f"a4.5 abstention {arm}",
            a45["arms"][arm]["abstention_absent"],
            GOLDEN["abstention_a4_5"][arm],
        )
    a46 = load_json("reports/A4-6-summary.json")
    for arm in ("base", "qwen", "ft"):
        expect(
            f"a4.6 f1 {arm}",
            [round(a46["arms"][arm]["f1_run1"], 2), round(a46["arms"][arm]["f1_run2"], 2)],
            GOLDEN["a4_6_f1"][arm],
        )
    a11 = load_json("reports/A11-summary.json")
    for arm in ("base", "qwen", "ft"):
        expect(
            f"a11 span {arm}",
            round(a11["runs"]["run1"][arm]["span_token_recall_ge_0.8_rate"], 3),
            GOLDEN["a11_span_rate"][arm],
        )
    expect(
        "a11 wiring evidence f1",
        round(a11["evidence_wiring_gold_as_predictions"]["Evidence F1"], 4),
        0.9998,
    )
    return problems


def main() -> int:
    if "--check" not in sys.argv:
        print(__doc__)
        return 2
    problems = check()
    for p in problems:
        print("reproduce:", p)
    print("reproduce check clean" if not problems else "reproduce check FAILED")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
