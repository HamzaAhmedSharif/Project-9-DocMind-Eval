"""E5 scoring: answered/bleed/abstention, gaps, HY2/HY4/HY5."""

import hashlib
import importlib.util
import json
import re
import unicodedata
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
SEED = 20261211
spec = importlib.util.spec_from_file_location("p7s", REPO / "evaluation/frozen/p7_scoring.py")
scoring = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scoring)

spec = importlib.util.spec_from_file_location("abst", REPO / "evaluation/abstention.py")
abstention = importlib.util.module_from_spec(spec)
spec.loader.exec_module(abstention)
is_abstention_primary = abstention.is_abstention_primary
spec = importlib.util.spec_from_file_location("p7q", REPO / "evaluation/frozen/p7_questions.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("\u2010", "-").replace("\u2011", "-").replace("\u00ad", "")
    return re.sub(r"\s+", " ", s).strip().lower()


def load_jsonl(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


gens = {
    (g["arm"], g["rung"], g["set"], g["qid"]): g
    for g in load_jsonl(REPO / "evaluation/results/generations_e5.jsonl")
}
print("generations", len(gens))
hold_rows = [
    r for r in load_jsonl(REPO / "evaluation/frozen/holdout_questions.jsonl") if r.get("answerable")
]
ann = {
    a["fact_id"]: a for a in load_jsonl(REPO / "evaluation/annotations/evidence_sentences.jsonl")
}
chunk_tables = {
    "R0": {c["chunk_id"]: c["text"] for c in load_jsonl(REPO / "corpus/chunks_r0.jsonl")},
    "R3": {c["chunk_id"]: c["text"] for c in load_jsonl(REPO / "corpus/chunks_r3.jsonl")},
}
chunk_tables["R1"] = chunk_tables["R2"] = chunk_tables["R0"]
traces = {}
for rung in ("R0", "R1", "R2", "R3"):
    traces[rung] = {
        t["qid"]: t["chunk_ids"]
        for t in load_jsonl(REPO / f"evaluation/results/traces_{rung}_hold.jsonl")
    }

# fact rows per rung/arm (FT all rungs, base R1/R3)
fact_rows = {}
for arm, rungs in (("ft", ("R0", "R1", "R2", "R3")), ("base", ("R1", "R3"))):
    for rung in rungs:
        rows = []
        for r in hold_rows:
            texts = [chunk_tables[rung][cid] for cid in traces[rung][r["id"]]]
            ctx = norm(" ".join(texts))
            answer = gens[(arm, rung, "hold", r["id"])]["answer"]
            cleaned = scoring.clean(answer)
            for fi, fact in enumerate(r["key_facts"]):
                sent = (ann.get(f"{r['id']}#{fi}") or {}).get("sentence", "")
                rows.append(
                    {
                        "qid": r["id"],
                        "paper": r["paper_id"],
                        "fact": fi,
                        "presence": int(
                            any(re.search(p, ctx, re.IGNORECASE) for p in fact["accept"] if p)
                        ),
                        "bearing": int(bool(sent) and any(sent in norm(t) for t in texts)),
                        "answered": int(
                            any(re.search(p, cleaned, re.IGNORECASE) for p in fact["accept"] if p)
                        ),
                    }
                )
        fact_rows[(arm, rung)] = rows

rng = np.random.default_rng(SEED)
papers = sorted({r["paper_id"] for r in hold_rows})


def boot(rows, fn, n=10000):
    by = defaultdict(list)
    for x in rows:
        by[x["paper"]].append(x)
    vals = []
    for _ in range(n):
        flat = [x for p in rng.choice(papers, len(papers)) for x in by[p]]
        vals.append(fn(flat))
    return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]


summary = {"rungs": {}}
for (arm, rung), rows in fact_rows.items():
    entry = {}
    for metric in ("presence", "bearing", "answered"):
        entry[metric] = {
            "hits": int(sum(x[metric] for x in rows)),
            "n": len(rows),
            "point": round(float(np.mean([x[metric] for x in rows])), 4),
        }
    entry["gap_ret"] = round(entry["presence"]["point"] - entry["bearing"]["point"], 4)
    entry["gap_gen"] = round(entry["bearing"]["point"] - entry["answered"]["point"], 4)
    entry["gap_gen_ci95"] = boot(rows, lambda f: np.mean([x["bearing"] - x["answered"] for x in f]))
    entry["bleed"] = int(sum(1 for x in rows if x["answered"] and not x["presence"]))
    summary["rungs"][f"{arm}_{rung}"] = entry

# HY4: Gap_ret at R1 >= 0.05, CI lower > 0
r1 = fact_rows[("ft", "R1")]
gap_ci = boot(r1, lambda f: np.mean([x["presence"] - x["bearing"] for x in f]))
gap_point = float(np.mean([x["presence"] - x["bearing"] for x in r1]))
summary["HY4"] = {
    "gap_ret_R1": round(gap_point, 4),
    "ci95": gap_ci,
    "verdict": (
        "CONFIRMED"
        if gap_point >= 0.05 and gap_ci[0] > 0
        else "REFUTED at the pre-registered floor"
        if gap_ci[1] < 0.05
        else "INCONCLUSIVE"
    ),
}


# HY5: answered rate bearing vs present-not-bearing (FT R1; pool if n<15)
def hy5(rows):
    bearing = [x for x in rows if x["bearing"]]
    pnb = [x for x in rows if x["presence"] and not x["bearing"]]
    if len(pnb) < 15:
        return None, len(pnb)
    diff = np.mean([x["answered"] for x in bearing]) - np.mean([x["answered"] for x in pnb])

    def fn(f):
        b = [x for x in f if x["bearing"]]
        p = [x for x in f if x["presence"] and not x["bearing"]]
        if not b or not p:
            return 0.0
        return np.mean([x["answered"] for x in b]) - np.mean([x["answered"] for x in p])

    return (
        round(float(diff), 4),
        boot(rows, fn),
        round(float(np.mean([x["answered"] for x in bearing])), 4),
        round(float(np.mean([x["answered"] for x in pnb])), 4),
        len(bearing),
    ), len(pnb)


res, n_pnb = hy5(r1)
pooled = False
if res is None:
    pooled_rows = [x for rung in ("R0", "R1", "R2", "R3") for x in fact_rows[("ft", rung)]]
    res, n_pnb = hy5(pooled_rows)
    pooled = True
if res is None:
    summary["HY5"] = {"verdict": "NOT ASSESSABLE", "n_pnb": n_pnb}
else:
    diff, ci, rate_b, rate_p, n_b = res
    summary["HY5"] = {
        "pooled_R0_R3": pooled,
        "n_bearing": n_b,
        "n_pnb": n_pnb,
        "answered_rate_bearing": rate_b,
        "answered_rate_pnb": rate_p,
        "diff": diff,
        "ci95": ci,
        "verdict": (
            "CONFIRMED"
            if ci[0] > 0 and diff >= 0.15
            else "REFUTED at the pre-registered floor"
            if ci[1] < 0.15
            else "INCONCLUSIVE"
        ),
    }

# HY2 closed-book: control coverage vs HOLD coverage (base, no context)
ctrl_facts = []
for q in mod.QUESTIONS:
    if q.get("type") != "doc":
        continue
    answer = gens[("closed", "CB", "control", q["id"])]["answer"]
    cleaned = scoring.clean(answer)
    for fact in q.get("key_facts", []):
        ctrl_facts.append(
            {
                "qid": q["id"],
                "hit": int(bool(re.search(fact["answer_regex"], cleaned, re.IGNORECASE))),
            }
        )
hold_cb = []
for r in hold_rows:
    answer = gens[("closed", "CB", "hold", r["id"])]["answer"]
    cleaned = scoring.clean(answer)
    for fact in r["key_facts"]:
        hold_cb.append(
            {
                "paper": r["paper_id"],
                "hit": int(any(re.search(p, cleaned, re.IGNORECASE) for p in fact["accept"] if p)),
            }
        )
ctrl_rate = float(np.mean([x["hit"] for x in ctrl_facts]))
hold_rate = float(np.mean([x["hit"] for x in hold_cb]))
qids = sorted({x["qid"] for x in ctrl_facts})
by_q = defaultdict(list)
for x in ctrl_facts:
    by_q[x["qid"]].append(x)
by_p = defaultdict(list)
for x in hold_cb:
    by_p[x["paper"]].append(x)
vals = []
for _ in range(10000):
    c = [x for q in rng.choice(qids, len(qids)) for x in by_q[q]]
    h = [x for p in rng.choice(papers, len(papers)) for x in by_p[p]]
    vals.append(np.mean([x["hit"] for x in c]) - np.mean([x["hit"] for x in h]))
ci = [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]
diff = ctrl_rate - hold_rate
summary["HY2"] = {
    "control_coverage": f"{sum(x['hit'] for x in ctrl_facts)}/{len(ctrl_facts)}",
    "control_rate": round(ctrl_rate, 4),
    "hold_coverage": f"{sum(x['hit'] for x in hold_cb)}/{len(hold_cb)}",
    "hold_rate": round(hold_rate, 4),
    "diff": round(diff, 4),
    "ci95": ci,
    "verdict": (
        "CONFIRMED"
        if ci[0] > 0 and diff >= 0.10
        else "REFUTED at the pre-registered floor"
        if ci[1] < 0.10
        else "INCONCLUSIVE"
    ),
}

# abstention on absent questions (HOLD 12 + control absent)
all_hold = load_jsonl(REPO / "evaluation/frozen/holdout_questions.jsonl")
absent = [r["id"] for r in all_hold if not r.get("answerable")]
ctrl_absent = [q["id"] for q in mod.QUESTIONS if q.get("type") == "absent"]
summary["abstention"] = {}
for arm, rungs in (("ft", ("R0", "R1", "R2", "R3")), ("base", ("R1", "R3"))):
    for rung in rungs:
        h = sum(is_abstention_primary(gens[(arm, rung, "hold", q)]["answer"]) for q in absent)
        c = sum(
            is_abstention_primary(gens[(arm, rung, "control", q)]["answer"]) for q in ctrl_absent
        )
        summary["abstention"][f"{arm}_{rung}"] = {
            "hold_absent": f"{h}/{len(absent)}",
            "control_absent": f"{c}/{len(ctrl_absent)}",
        }

# control answered (doc facts) FT/base
summary["control_answered"] = {}
for arm, rungs in (("ft", ("R0", "R1", "R2", "R3")), ("base", ("R1", "R3"))):
    for rung in rungs:
        hits = total = 0
        for q in mod.QUESTIONS:
            if q.get("type") != "doc":
                continue
            cleaned = scoring.clean(gens[(arm, rung, "control", q["id"])]["answer"])
            for fact in q.get("key_facts", []):
                total += 1
                hits += int(bool(re.search(fact["answer_regex"], cleaned, re.IGNORECASE)))
        summary["control_answered"][f"{arm}_{rung}"] = f"{hits}/{total}"

pecs = [g["prompt_eval_count"] for g in gens.values() if g["prompt_eval_count"]]
summary["prompt_eval_count_max"] = max(pecs)
det = load_jsonl(REPO / "evaluation/results/determinism_e5.jsonl")
summary["determinism"] = f"{sum(d['identical'] for d in det)}/{len(det)}"
print(json.dumps(summary, indent=1))
(REPO / "reports/E5-summary.json").write_text(
    json.dumps(summary, indent=1), encoding="utf-8", newline="\n"
)
gen_path = REPO / "evaluation/results/generations_e5.jsonl"
digest = hashlib.sha256(gen_path.read_bytes()).hexdigest()
with (REPO / "reports/ledger.jsonl").open("a", encoding="utf-8", newline="\n") as fh:
    fh.write(
        json.dumps(
            {
                "ts": datetime.now(timezone.utc).isoformat(),
                "milestone": "E5",
                "file": "evaluation/results/generations_e5.jsonl",
                "sha256": digest,
                "n_generations": len(gens),
            }
        )
        + "\n"
    )
print("generations sha256", digest[:16])
print("E5 SCORE DONE")
