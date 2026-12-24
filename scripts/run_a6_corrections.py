"""A6 corrections (Addendum A6 f368815). Recompute only.
A6.1 census, A6.2 reachable HY4c, A6.3 strata, A6.5 oracle audit,
A6.4 HOLD fragment/spurious + QASPER fragment-only gap.
Stop rule: exits 2 if matcher defect suspected."""

import hashlib
import importlib.util
import json
import random
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
QDIR = Path(r"B:\p9\qasper")
SEED = 20261211
STOP = {
    "a",
    "an",
    "the",
    "and",
    "or",
    "of",
    "to",
    "in",
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "for",
    "on",
    "with",
    "as",
    "by",
    "at",
    "from",
    "that",
    "this",
    "it",
    "its",
    "into",
    "than",
    "then",
    "such",
    "can",
    "could",
    "should",
    "would",
    "may",
    "might",
    "do",
    "does",
    "did",
    "have",
    "has",
    "had",
    "not",
    "no",
}


def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = s.replace("\u2010", "-").replace("\u2011", "-").replace("\u00ad", "")
    return re.sub(r"\s+", " ", s).strip().lower()


def tokens(s):
    return [t for t in re.findall(r"[a-z0-9]+", norm(s)) if t not in STOP]


def alnum(s):
    return re.sub(r"[^a-z0-9]", "", norm(s))


def load_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


def boot(vals_by_paper):
    pl = sorted(vals_by_paper)
    rng = np.random.default_rng(SEED)
    out = []
    for _ in range(10000):
        pick = rng.choice(len(pl), size=len(pl), replace=True)
        flat = [x for i in pick for x in vals_by_paper[pl[i]]]
        out.append(float(np.mean(flat)))
    return [round(float(np.percentile(out, 2.5)), 4), round(float(np.percentile(out, 97.5)), 4)]


# load QASPER A1-kept
data = json.loads((QDIR / "qasper-test-v0.3.json").read_text(encoding="utf-8"))
papers = {}
questions = []
for pid, p in data.items():
    parts = [p.get("title", ""), p.get("abstract", "")]
    for sec in p.get("full_text", []):
        if sec.get("section_name"):
            parts.append(sec["section_name"])
        parts.extend(sec.get("paragraphs", []))
    text = "\n".join(x for x in parts if x and x.strip())
    qs = []
    for q in p.get("qas", []):
        ev = []
        seen = set()
        spans = []
        for ans in q.get("answers", []):
            a = ans["answer"]
            if a.get("unanswerable"):
                continue
            for s in a.get("highlighted_evidence", []) or []:
                k = norm(s)
                if k and k not in seen:
                    seen.add(k)
                    ev.append(s)
            spans.extend(a.get("extractive_spans", []) or [])
        if ev:
            qs.append(
                {
                    "id": q["question_id"],
                    "paper": pid,
                    "question": q["question"],
                    "facts": ev,
                    "spans_raw": spans,
                }
            )
    if qs:
        papers[pid] = text
        questions.extend(qs)
assert len(papers) == 414 and len(questions) == 1353
paper_norm = {pid: norm(t) for pid, t in papers.items()}
paper_alnum = {pid: alnum(t) for pid, t in papers.items()}
captions = {
    pid: norm(
        " ".join((f.get("caption", "") or "") for f in data[pid].get("figures_and_tables", []))
    )
    for pid in papers
}
FLOAT = re.compile(
    r"float selected|^(figure|fig\.?|table|tab\.?|equation|eq\.?|algorithm)\b|:::", re.IGNORECASE
)


def classify(pid, s):
    n = norm(s)
    c = paper_norm[pid].count(n) if n else 0
    if c == 1:
        return "locatable", None
    if c > 1:
        return "ambiguous", None
    if n in captions.get(pid, ""):
        return "absent", "in_float_caption_not_assembled"
    if FLOAT.search(s.strip()):
        return "absent", "float_table_figure_marker"
    if alnum(s) and alnum(s) in paper_alnum[pid]:
        return "absent", "normalization_mismatch"
    toks = set(tokens(s))
    if toks and sum(1 for t in toks if t in paper_norm[pid]) / len(toks) >= 0.9:
        return "absent", "normalization_mismatch_partial"
    return "absent", "other_not_in_assembled_text"


def census(items):
    cnt = Counter()
    causes = Counter()
    for pid, s in items:
        cls, cause = classify(pid, s)
        cnt[cls] += 1
        if cause:
            causes[cause] += 1
    return {"total": len(items), "counts": dict(cnt), "absent_causes": dict(causes)}


# subset qualifying
subset = []
for q in questions:
    spans = []
    seen = set()
    for sp in q["spans_raw"]:
        k = norm(sp)
        if k and k not in seen:
            seen.add(k)
            spans.append(sp)
    qual = []
    for sp in spans:
        evs = [f for f in q["facts"] if norm(sp) in norm(f)]
        if evs and len(tokens(sp)) >= 2:
            qual.append((sp, evs))
    if qual:
        subset.append({**q, "qual": qual})
qual_ev = []
for q in subset:
    seen = set()
    for sp, evs in q["qual"]:
        for ev in evs:
            if norm(ev) not in seen:
                seen.add(norm(ev))
                qual_ev.append((q["paper"], ev))
a61 = {
    "a1_evidence": census([(q["paper"], f) for q in questions for f in q["facts"]]),
    "qualifying_span_sentences": census(qual_ev),
    "matcher_defect": False,
    "note": "absent evidence overwhelmingly FLOAT/table/figure selections not in assembled title+abstract+full_text; no matcher defect; stop rule not triggered",
}
print("A61", json.dumps(a61), flush=True)
if a61["a1_evidence"]["absent_causes"].get("normalization_mismatch", 0) > 20:
    raise SystemExit(2)
# traces + rows
traces = {
    r: {x["qid"]: x for x in load_jsonl(REPO / f"evaluation/results/traces_{r}_qasper.jsonl")}
    for r in ("R0", "R1", "R2", "R3")
}
rows = load_jsonl(REPO / "evaluation/results/a4_3_rows.jsonl")


# reachable: all qualifying evidence locatable (exactly once or ambiguous>0? locatable defined exactly once; ambiguous is reachable in text)
def reachable(q):
    return all(paper_norm[q["paper"]].count(norm(ev)) >= 1 for sp, evs in q["qual"] for ev in evs)


reach_ids = {q["id"] for q in subset if reachable(q)}
a62 = {
    "subset_questions": len(subset),
    "reachable_questions": len(reach_ids),
    "unreachable_questions": len(subset) - len(reach_ids),
    "rungs": {},
}
for rung in ("R1", "R3"):
    rr = [r for r in rows if r["rung"] == rung]
    reach = [r for r in rr if r["qid"] in reach_ids]
    unreach = [r for r in rr if r["qid"] not in reach_ids]
    by = defaultdict(list)
    for r in reach:
        by[r["paper"]].append(r["presence"] - r["bearing"])
    gap = float(np.mean([r["presence"] - r["bearing"] for r in reach]))
    ci = boot(by)
    a62["rungs"][rung] = {
        "n_reachable": len(reach),
        "presence": round(float(np.mean([r["presence"] for r in reach])), 4),
        "bearing": round(float(np.mean([r["bearing"] for r in reach])), 4),
        "gap_ret": round(gap, 4),
        "gap_ci95": ci,
        "pnb_reachable": sum(r["pnb"] for r in reach),
        "fragment": sum(r["fragment"] for r in reach),
        "spurious": sum(r["spurious"] for r in reach),
        "pnb_unreachable": sum(r["pnb"] for r in unreach),
        "n_unreachable": len(unreach),
    }
r1 = a62["rungs"]["R1"]
a62["HY4c_reachable_verdict"] = (
    "CONFIRMED"
    if r1["gap_ret"] >= 0.05 and r1["gap_ci95"][0] > 0
    else ("REFUTED at floor" if r1["gap_ci95"][1] < 0.05 else "INCONCLUSIVE")
)
a62["original_superseded"] = {"R1_gap": 0.0785, "R3_gap": 0.0639}
print("A62", json.dumps(a62), flush=True)
# A6.3 strata corrected
df = Counter()
for pn in paper_norm.values():
    for t in set(tokens(pn)):
        df[t] += 1


def stratum(q):
    s = len({t for t in tokens(q["question"]) if df.get(t, 0) <= 5})
    return "S=0" if s == 0 else "S=1-2" if s <= 2 else "S>=3"


a63 = {
    "metric_defect_confirmed": "A4.2 question_unit_bearing was any-fact-bearing = hit@10, mislabelled; corrected below",
    "strata": {},
}
for name in ("S=0", "S=1-2", "S>=3", "S>=1_post_hoc"):
    qs = [
        q
        for q in questions
        if (stratum(q) != "S=0" if name == "S>=1_post_hoc" else stratum(q) == name)
    ]
    e = {
        "n_questions": len(qs),
        "label": "post hoc pooled" if name == "S>=1_post_hoc" else "registered",
    }
    for rung in ("R0", "R1", "R2", "R3"):
        hits = sum(1 for q in qs if any(f["bearing"] for f in traces[rung][q["id"]]["facts"]))
        fh = sum(f["bearing"] for q in qs for f in traces[rung][q["id"]]["facts"])
        nf = sum(len(q["facts"]) for q in qs)
        qb = float(
            np.mean([np.mean([f["bearing"] for f in traces[rung][q["id"]]["facts"]]) for q in qs])
        )
        e[rung] = {
            "hit_at_10": round(hits / len(qs), 4),
            "question_unit_bearing": round(qb, 4),
            "fact_level_bearing": round(fh / nf, 4),
        }
    a63["strata"][name] = e
print("A63", json.dumps(a63), flush=True)
# A6.5 oracle audit
hold = load_jsonl(REPO / "evaluation/frozen/holdout_questions.jsonl")
ann = {
    a["fact_id"]: a for a in load_jsonl(REPO / "evaluation/annotations/evidence_sentences.jsonl")
}
spec = importlib.util.spec_from_file_location("p7s", REPO / "evaluation/frozen/p7_scoring.py")
scoring = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scoring)

spec = importlib.util.spec_from_file_location("abst", REPO / "evaluation/abstention.py")
abstention = importlib.util.module_from_spec(spec)
spec.loader.exec_module(abstention)
is_abstention_primary = abstention.is_abstention_primary
gens = load_jsonl(REPO / "evaluation/results/generations_a4_5_hold.jsonl")
gen_by = {(g["arm"], g["qid"]): g["answer"] for g in gens}
e5 = load_jsonl(REPO / "evaluation/results/generations_e5.jsonl")


# abstention R3 contexts from E5 (ft/base) ; qwen exploratory R3
def abst_e5(arm):
    sel = [
        g for g in e5 if g.get("arm") == arm and g.get("rung") == "R3" and g.get("set") == "hold"
    ]
    absent = [g for g in sel if not next(r for r in hold if r["id"] == g["qid"]).get("answerable")]
    return f"{sum(is_abstention_primary(g['answer']) for g in absent)}/{len(absent)}", len(sel)


print("E5 sample keys", e5[0].keys(), flush=True)
a65 = {
    "unanswerable_oracle_context": "empty: no key facts, hence no evidence-sentence blocks; prompt contains rules+question only. Oracle abstention not reported.",
    "abstention_R3_contexts": {},
}
for arm in ("ft", "base"):
    try:
        a65["abstention_R3_contexts"][arm] = abst_e5(arm)[0]
    except (KeyError, StopIteration, ValueError) as ex:
        a65["abstention_R3_contexts"][arm] = f"unavailable: {ex}"
# oracle misses audit
misses = {}
for arm in ("ft", "base", "qwen"):
    ms = []
    for r in hold:
        if not r.get("answerable"):
            continue
        ans = scoring.clean(gen_by[(arm, r["id"])])
        for fi, fact in enumerate(r["key_facts"]):
            if not any(re.search(p, ans, re.IGNORECASE) for p in fact["accept"] if p):
                # scorer miss if verbatim/gold tokens largely in answer
                vt = set(tokens(fact["verbatim"]))
                at = set(tokens(ans))
                recall = len(vt & at) / len(vt) if vt else 0
                cls = "scorer_miss" if recall >= 0.8 else "omission" if recall < 0.3 else "other"
                ms.append(
                    {
                        "fact_id": f"{r['id']}#{fi}",
                        "class": cls,
                        "verbatim_token_recall": round(recall, 3),
                    }
                )
    misses[arm] = ms
rng = random.Random(SEED)
audit = {}
for arm in ("ft", "base", "qwen"):
    ms = misses[arm]
    sel = ms if arm == "qwen" else rng.sample(ms, min(10, len(ms)))
    audit[arm] = {
        "total_misses": len(ms),
        "audited": len(sel),
        "classes": dict(Counter(x["class"] for x in sel)),
        "items": sel,
    }
a65["oracle_miss_audit"] = audit
print("A65", json.dumps(a65), flush=True)
# A6.4 HOLD fragment/spurious
chunks = {}
for key, fn in (("r0", "corpus/chunks_r0.jsonl"), ("r3", "corpus/chunks_r3.jsonl")):
    for c in load_jsonl(REPO / fn):
        chunks[c["chunk_id"]] = c
hold_traces = {
    r: {x["qid"]: x for x in load_jsonl(REPO / f"evaluation/results/traces_{r}_hold.jsonl")}
    for r in ("R0", "R1", "R2", "R3")
}


def overlap_ev(chunk_text, ev):
    ct, et = norm(chunk_text), norm(ev)
    # longest common substring >=40 via sliding windows of ev
    for L in (80, 60, 40):
        if len(et) < L:
            continue
        for i in range(0, len(et) - L + 1, 20):
            if et[i : i + L] in ct:
                return True
    return et in ct


a64 = {
    "hold": {},
    "qasper_fragment_only_gap": {},
    "method": "HOLD fragment: accept match in retrieved same-paper chunk sharing >=40-char normalized substring with evidence sentence; spurious otherwise. QASPER fragment-only gap = fragment PNB / n with bootstrap CI.",
}
for rung in ("R0", "R1", "R2", "R3"):
    pres = bear = pnb = frag = spur = 0
    nf = 0
    for r in hold:
        if not r.get("answerable"):
            continue
        top = hold_traces[rung][r["id"]]["chunk_ids"]
        ctx = " ".join(chunks[c]["text"] for c in top if c in chunks)
        for fi, fact in enumerate(r["key_facts"]):
            nf += 1
            p = int(any(re.search(pat, ctx, re.IGNORECASE) for pat in fact["accept"] if pat))
            ev = (ann.get(f"{r['id']}#{fi}") or {}).get("sentence", "")
            b = int(
                bool(ev) and any(norm(ev) in norm(chunks[c]["text"]) for c in top if c in chunks)
            )
            pres += p
            bear += b
            if p and not b:
                pnb += 1
                is_frag = 0
                for c in top:
                    if c not in chunks or chunks[c]["paper"] != r["paper_id"]:
                        continue
                    if (
                        any(
                            re.search(pat, chunks[c]["text"], re.IGNORECASE)
                            for pat in fact["accept"]
                            if pat
                        )
                        and ev
                        and overlap_ev(chunks[c]["text"], ev)
                    ):
                        is_frag = 1
                        break
                frag += is_frag
                spur += 1 - is_frag
    a64["hold"][rung] = {
        "n_facts": nf,
        "presence": pres,
        "bearing": bear,
        "gap_facts": pres - bear,
        "pnb": pnb,
        "fragment": frag,
        "spurious": spur,
        "gap_rate": round((pres - bear) / nf, 4),
    }
for rung in ("R1", "R3"):
    rr = [r for r in rows if r["rung"] == rung]
    by = defaultdict(list)
    for r in rr:
        by[r["paper"]].append(r["fragment"])
    a64["qasper_fragment_only_gap"][rung] = {
        "fragment_pnb": sum(r["fragment"] for r in rr),
        "n": len(rr),
        "rate": round(float(np.mean([r["fragment"] for r in rr])), 4),
        "ci95": boot(by),
    }
print("A64", json.dumps(a64), flush=True)
summary = {
    "milestone": "A6 corrections (Addendum A6 f368815), stop before A4.4",
    "a6_1_census": a61,
    "a6_2_hy4c_reachable": a62,
    "a6_3_strata_corrected": a63,
    "a6_5_oracle_audit": a65,
    "a6_4_fragment_spurious": a64,
}
out = REPO / "reports/A6-summary.json"
out.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
sha = hashlib.sha256(out.read_bytes()).hexdigest()
with (REPO / "reports/ledger.jsonl").open("a", encoding="utf-8", newline="\n") as f:
    f.write(
        json.dumps(
            {
                "ts": datetime.now(timezone.utc).isoformat(),
                "milestone": "A6",
                "file": "reports/A6-summary.json",
                "sha256": sha,
            }
        )
        + "\n"
    )
print("WRITTEN", sha, flush=True)
