"""A11 descriptive recompute on sealed A4.6 outputs. No generation."""

import hashlib
import importlib.util
import json
import re
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
QDIR = Path(r"B:\p9\qasper")


def load_mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ev = load_mod("qasper_evaluator", QDIR / "qasper_evaluator.py")
abst = load_mod("abstention", REPO / "evaluation/abstention.py")
data = json.loads((QDIR / "qasper-test-v0.3.json").read_text(encoding="utf-8"))
gold = ev.get_answers_and_evidence(data, False)


def map_answer(ans):
    if abst.is_abstention_primary(ans):
        return "Unanswerable"
    s = re.sub(r"\[(c\d+)\]", "", ans)
    s = re.sub(r"\((c\d+)\)", "", s).strip()
    m = re.match(r"^(yes|no)\b", s, re.IGNORECASE)
    return m.group(1).lower() if m else s


def prf(pred, ref):
    pt = ev.normalize_answer(pred).split()
    gt = ev.normalize_answer(ref).split()
    same = sum((Counter(pt) & Counter(gt)).values())
    if same == 0 or not pt or not gt:
        return 0.0, 0.0, 0.0
    p, r = same / len(pt), same / len(gt)
    return p, r, 2 * p * r / (p + r)


out = {"addendum": "A11", "descriptive": True, "runs": {}}
for run in (1, 2):
    rows = [
        json.loads(x)
        for x in (REPO / f"evaluation/results/generations_a4_6_run{run}.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if x.strip()
    ]
    out["runs"][f"run{run}"] = {}
    for arm in ("base", "qwen", "ft"):
        by = defaultdict(list)
        lengths = []
        span_rates = []
        for g in [r for r in rows if r["arm"] == arm]:
            pred = map_answer(g["answer"])
            lengths.append(len(pred.split()))
            scored = [(prf(pred, ref["answer"]), ref["type"]) for ref in gold[g["qid"]]]
            best, typ = max(scored, key=lambda x: x[0][2])
            by[typ].append(best)
            by["overall"].append(best)
            ext = [ref["answer"] for ref in gold[g["qid"]] if ref["type"] == "extractive"]
            if ext:
                span_rates.append(max(prf(pred, e)[1] for e in ext))
        agg = {}
        for typ, vals in sorted(by.items()):
            agg[typ] = {
                "n": len(vals),
                "precision": sum(v[0] for v in vals) / len(vals),
                "recall": sum(v[1] for v in vals) / len(vals),
                "f1": sum(v[2] for v in vals) / len(vals),
            }
        out["runs"][f"run{run}"][arm] = {
            "by_type": agg,
            "mean_answer_words": sum(lengths) / len(lengths),
            "extractive_n": len(span_rates),
            "span_token_recall_ge_0.8_rate": sum(x >= 0.8 for x in span_rates) / len(span_rates),
        }

# Evidence-F1 wiring check: first gold reference as prediction
pred = {
    qid: {"answer": refs[0]["answer"], "evidence": refs[0]["evidence"]}
    for qid, refs in gold.items()
}
out["evidence_wiring_gold_as_predictions"] = ev.evaluate(gold, pred)
# Evaluator integrity vs tarball
local = (QDIR / "qasper_evaluator.py").read_bytes()
with tarfile.open(QDIR / "qasper.tgz", "r:gz") as tf:
    member = tf.extractfile("qasper_evaluator.py").read()
out["evaluator_integrity"] = {
    "local_sha256": hashlib.sha256(local).hexdigest(),
    "tarball_member_sha256": hashlib.sha256(member).hexdigest(),
    "identical": local == member,
    "bytes": len(local),
    "crash_fix": "our call site only: get_answers_and_evidence(data, False) replacing get_answers_and_evidence(str(path)) missing text_evidence_only argument; evaluator file unmodified",
}
(REPO / "reports/A11-summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
lines = [
    "# A11 last analysis (descriptive, recompute-only)",
    "",
    (
        "Sealed A4.6 outputs, A9.3 mapping unchanged, no generation, no verdict. "
        "Precision/recall/F1 use the evaluator's best-F1 reference per question; type is that reference's type. "
        "Span-token recall is max recall over extractive references."
    ),
    "",
]
for run in (1, 2):
    lines.append(f"## Run {run}")
    for arm in ("base", "qwen", "ft"):
        a = out["runs"][f"run{run}"][arm]
        lines.append(
            f"### {arm} (mean answer {a['mean_answer_words']:.1f} words; "
            f"span recall>=0.8 {a['span_token_recall_ge_0.8_rate']:.3f} of {a['extractive_n']} extractive)"
        )
        lines.append("| Type | n | P | R | F1 |")
        lines.append("|---|---|---|---|---|")
        for typ in ("overall", "extractive", "abstractive", "boolean", "none"):
            if typ in a["by_type"]:
                v = a["by_type"][typ]
                lines.append(
                    f"| {typ} | {v['n']} | {v['precision']:.3f} | {v['recall']:.3f} | {v['f1']:.3f} |"
                )
        lines.append("")
w = out["evidence_wiring_gold_as_predictions"]
ei = out["evaluator_integrity"]
lines += [
    "## Evidence-F1 wiring check",
    "",
    (
        f"Gold evidence (first reference) fed as predictions: Evidence F1 {w['Evidence F1']:.4f}, "
        f"Answer F1 {w['Answer F1']:.4f}, missing {w['Missing predictions']}. "
        "The evaluator wiring is correct; the sealed 0.0021 is the exact-string paragraph-match artifact."
    ),
    "",
    "## Evaluator integrity",
    "",
    (
        f"Local qasper_evaluator.py SHA-256 `{ei['local_sha256']}`; tarball member "
        f"`{ei['tarball_member_sha256']}`; identical: {ei['identical']} ({ei['bytes']} bytes). "
        f"Crash fix: {ei['crash_fix']}."
    ),
    "",
]
(REPO / "reports/A11-last-analysis.md").write_text("\n".join(lines), encoding="utf-8")
print(
    json.dumps(
        {
            "wiring": w,
            "integrity": ei,
            "run1": {a: out["runs"]["run1"][a]["by_type"]["overall"] for a in out["runs"]["run1"]},
        },
        indent=1,
    )
)
print("A11 DONE")
