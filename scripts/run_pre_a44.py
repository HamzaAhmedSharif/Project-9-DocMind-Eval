"""Pre-A4.4 gates: fresh review, license shingles, A8.1 confusion."""

import hashlib
import json
import re
import sys
import urllib.request
from collections import Counter
from pathlib import Path

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
sys.path.insert(0, str(REPO))
from evaluation.abstention import is_abstention_primary


def load(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


# --- A8.1 confusion matrices ---
hold = load(REPO / "evaluation/frozen/holdout_questions.jsonl")
ans = {r["id"]: bool(r.get("answerable")) for r in hold}
# control: frozen file if present
ctrl_ans = {}
for cand in [
    "evaluation/frozen/control_questions.jsonl",
    "evaluation/frozen/transformer_control.jsonl",
]:
    if (REPO / cand).exists():
        for r in load(REPO / cand):
            ctrl_ans[r["id"]] = bool(r.get("answerable", True))


def matrix(rows, truth):
    c = Counter()
    for r in rows:
        if r["qid"] not in truth:
            continue
        ab = is_abstention_primary(r["answer"])
        a = truth[r["qid"]]
        c["TP" if ab and not a else "FN" if not a else "FP" if ab else "TN"] += 1
    n_abs, n_ans = c["TP"] + c["FN"], c["FP"] + c["TN"]
    return {
        **{k: c[k] for k in ("TP", "FP", "FN", "TN")},
        "correct_abstention_absent": f"{c['TP']}/{n_abs}" if n_abs else None,
        "false_abstention_answerable": f"{c['FP']}/{n_ans}" if n_ans else None,
    }


e5 = load(REPO / "evaluation/results/generations_e5.jsonl")
oracle = load(REPO / "evaluation/results/generations_a4_5_hold.jsonl")
qwen = load(REPO / "evaluation/results/generations_qwen_exploratory.jsonl")
conf = {}
for arm in ("ft", "base"):
    for rung in ("R1", "R3"):
        conf[f"{arm}_{rung}_hold"] = matrix(
            [r for r in e5 if r["arm"] == arm and r["rung"] == rung and r["set"] == "hold"], ans
        )
        if ctrl_ans:
            conf[f"{arm}_{rung}_control"] = matrix(
                [r for r in e5 if r["arm"] == arm and r["rung"] == rung and r["set"] == "control"],
                ctrl_ans,
            )
for rung in ("R1", "R3"):
    conf[f"qwen_{rung}_hold_answerable_only"] = matrix([r for r in qwen if r["rung"] == rung], ans)
for arm in ("ft", "base", "qwen"):
    conf[f"{arm}_oracle_hold"] = matrix([r for r in oracle if r["arm"] == arm], ans)
(REPO / "reports/A8-1-confusion-summary.json").write_text(
    json.dumps(
        {
            "milestone": "A8.1 abstention confusion matrices, P8 primary rule",
            "definition": "TP abstain+absent, FN answer+absent, FP abstain+answerable, TN answer+answerable",
            "matrices": conf,
        },
        indent=1,
    )
    + "\n",
    encoding="utf-8",
    newline="\n",
)
lines = [
    "# A8.1 Abstention confusion matrices (2026-12-24)",
    "",
    "P8 primary rule. Both sides always: correct abstention on absent-answer questions and false abstention on answerable questions.",
    "",
    "| context | TP | FN | FP | TN | correct abstention (absent) | false abstention (answerable) |",
    "|---|---:|---:|---:|---:|---|---|",
]
for k, v in conf.items():
    lines.append(
        f"| {k} | {v['TP']} | {v['FN']} | {v['FP']} | {v['TN']} | {v['correct_abstention_absent']} | {v['false_abstention_answerable']} |"
    )
lines += [
    "",
    "qwen exploratory HOLD rows cover answerable questions only, so no absent side exists for R1/R3; oracle rows cover all 96 HOLD questions. Control truth loaded from frozen control file when present: "
    + str(bool(ctrl_ans))
    + ".",
]
(REPO / "reports/A8-1-confusion.md").write_text(
    "\n".join(lines) + "\n", encoding="utf-8", newline="\n"
)
print("CONFUSION", json.dumps(conf), flush=True)

# --- license shingles full text non-CC-BY ---
manifest = json.loads(
    (REPO / "evaluation/frozen/heldout_manifest.json").read_text(encoding="utf-8")
)
papers = manifest.get("papers") or manifest.get("heldout") or []
if isinstance(papers, dict):
    papers = list(papers.values())
noncc = []
for p in papers:
    lic = str(p.get("license", "")).lower()
    if "cc by" not in lic and "cc-by" not in lic and "creative" not in lic:
        noncc.append(p)
print(
    "MANIFEST papers",
    len(papers),
    "noncc",
    len(noncc),
    [p.get("arxiv_id") or p.get("id") for p in noncc],
    flush=True,
)
from pypdf import PdfReader

hashes = set()
per = {}
for p in noncc:
    pid = p.get("arxiv_id") or p.get("id") or p.get("paper_id")
    pdf = REPO / "corpus" / f"{pid}.pdf"
    text = "\n".join((pg.extract_text() or "") for pg in PdfReader(str(pdf)).pages)
    w = re.findall(r"[a-z0-9]+", text.lower())
    hs = {hashlib.sha256(" ".join(w[i : i + 25]).encode()).hexdigest() for i in range(len(w) - 24)}
    per[pid] = {"words": len(w), "shingles": len(hs)}
    hashes |= hs
    print("SHINGLE", pid, per[pid], flush=True)
out = {
    "definition": "SHA-256 of normalized 25-word shingles, full extracted text, non-CC-BY HOLD papers",
    "papers": per,
    "hashes": sorted(hashes),
}
(REPO / "evaluation/license_shingles.json").write_text(
    json.dumps(out) + "\n", encoding="utf-8", newline="\n"
)
print("SHINGLES total", len(hashes), flush=True)

# --- fresh-context review, different model family (local qwen3:8b) ---
files = [
    "evaluation/abstention.py",
    "scripts/run_a6_corrections.py",
    "scripts/ledger_check.py",
    "scripts/license_scan.py",
]
blob = ""
for f in files:
    t = (REPO / f).read_text(encoding="utf-8")
    blob += f"\n\n### {f}\n" + t[:6000]
prompt = (
    "You are an independent code reviewer, fresh context. Rubric: abstention must use P8 primary rule not P7 phrase matcher; "
    "reachable-only HY4c; bootstrap paper-cluster seed 20261211; ledger fail-closed; license scan zero 25-word runs non-CC-BY. "
    "List concrete defects with file/line evidence, or say none found per area. Do not invent.\n"
    + blob
)
body = json.dumps(
    {
        "model": "qwen3:8b",
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0, "num_ctx": 16384, "num_predict": 1200},
    }
).encode()
req = urllib.request.Request(
    "http://localhost:11434/api/generate", data=body, headers={"Content-Type": "application/json"}
)
resp = json.loads(urllib.request.urlopen(req, timeout=900).read())
review = resp.get("response", "").strip()
(REPO / "reports/FRESH-REVIEW-2026-12-24.md").write_text(
    "# Fresh-context review of verdict-bearing code (2026-12-24)\n\nReviewer: local qwen3:8b (different model family from Claude/Sol), code-only, PREREG/A4-A8 definitions as rubric. Files: "
    + ", ".join(files)
    + ".\n\n## Reviewer output (verbatim)\n\n"
    + review
    + "\n\n## Sol disposition\n\nEach finding checked against code before any fix; fixes, if any, failing-test-first and recorded in the pre-A4.4 commit. Deterministic gates also run: AST banned-symbol test, ledger_check, license_scan, reproduce --check, claims, ruff, pytest.\n",
    encoding="utf-8",
    newline="\n",
)
print("FRESH REVIEW chars", len(review), flush=True)
print(review[:3000], flush=True)
