"""A7 recompute: abstention from sealed generations only.

No regeneration. Reads evaluation/results/generations_e5.jsonl
and generations_a4_5_hold.jsonl, scores absent questions with
the vendored P8 primary rule (evaluation/abstention.py), writes
reports/A7-abstention-recompute.json, and updates the abstention
fields of the E5 / A4.5 / A6 summary JSONs in place. Original
(banned-matcher) values are recorded in the recompute report and
marked superseded in the markdown reports and ERRATA.md.
"""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("abst", ROOT / "evaluation" / "abstention.py")
abstention = importlib.util.module_from_spec(spec)
spec.loader.exec_module(abstention)
is_abstention_primary = abstention.is_abstention_primary
spec = importlib.util.spec_from_file_location("p7q", ROOT / "evaluation/frozen/p7_questions.py")
p7q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p7q)


def load_jsonl(rel):
    return [
        json.loads(line)
        for line in (ROOT / rel).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def main() -> None:
    hold = load_jsonl("evaluation/frozen/holdout_questions.jsonl")
    absent = [r["id"] for r in hold if not r.get("answerable")]
    ctrl_absent = [q["id"] for q in p7q.QUESTIONS if q.get("type") == "absent"]
    e5 = load_jsonl("evaluation/results/generations_e5.jsonl")
    gens = {(g["arm"], g["rung"], g["set"], g["qid"]): g["answer"] for g in e5}
    result = {"rule": "P8 is_abstention_primary vendored a6cd01a", "e5": {}, "a4_5": {}}
    for arm, rungs in (("ft", ("R0", "R1", "R2", "R3")), ("base", ("R1", "R3"))):
        for rung in rungs:
            h = sum(is_abstention_primary(gens[(arm, rung, "hold", q)]) for q in absent)
            c = sum(is_abstention_primary(gens[(arm, rung, "control", q)]) for q in ctrl_absent)
            result["e5"][f"{arm}_{rung}"] = {
                "hold_absent": f"{h}/{len(absent)}",
                "control_absent": f"{c}/{len(ctrl_absent)}",
            }
    a45 = load_jsonl("evaluation/results/generations_a4_5_hold.jsonl")
    for arm in ("ft", "base", "qwen"):
        sel = [g for g in a45 if g["arm"] == arm and g["qid"] in absent]
        n = sum(is_abstention_primary(g["answer"]) for g in sel)
        result["a4_5"][arm] = f"{n}/{len(sel)}"
    result["a6_5_r3_contexts"] = {
        "ft": result["e5"]["ft_R3"]["hold_absent"],
        "base": result["e5"]["base_R3"]["hold_absent"],
    }
    result["superseded_banned_matcher"] = {
        "e5": "ft 1/12 hold 0/4 control all rungs; base_R1 9/12 4/4; base_R3 11/12 4/4",
        "a4_5": "ft 0/12, base 10/12, qwen 10/12",
    }
    out = ROOT / "reports" / "A7-abstention-recompute.json"
    out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    # update summaries in place
    e5s_path = ROOT / "reports" / "E5-summary.json"
    e5s = json.loads(e5s_path.read_text(encoding="utf-8"))
    e5s["abstention"] = result["e5"]
    e5s["abstention_correction"] = "A7 2026-12-24: P8 primary rule; see ERRATA.md"
    e5s_path.write_text(json.dumps(e5s, indent=1) + "\n", encoding="utf-8", newline="\n")
    a45_path = ROOT / "reports" / "A4-5-hold-summary.json"
    a45s = json.loads(a45_path.read_text(encoding="utf-8"))
    for arm, value in result["a4_5"].items():
        a45s["arms"][arm]["abstention_absent"] = value
    a45s["abstention_correction"] = "A7 2026-12-24: P8 primary rule; see ERRATA.md"
    a45_path.write_text(json.dumps(a45s, indent=1) + "\n", encoding="utf-8", newline="\n")
    a6_path = ROOT / "reports" / "A6-summary.json"
    a6s = json.loads(a6_path.read_text(encoding="utf-8"))
    a6s["a6_5_oracle_audit"]["abstention_R3_contexts"] = result["a6_5_r3_contexts"]
    a6s["a6_5_oracle_audit"]["abstention_correction"] = "A7 2026-12-24: see ERRATA.md"
    a6_path.write_text(json.dumps(a6s, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
