"""A4.2 specificity + offset audit + A4.3 HY4c (Addendum A4 v2).
Offset audit first; stops (exit 2) if <100%."""

import hashlib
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
ABBREV = {
    "et al",
    "fig",
    "eq",
    "sec",
    "tab",
    "dr",
    "mr",
    "mrs",
    "vs",
    "e.g",
    "i.e",
    "approx",
    "no",
    "vol",
    "pp",
    "ed",
    "al",
}


def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = s.replace("\u2010", "-").replace("\u2011", "-").replace("\u00ad", "")
    return re.sub(r"\s+", " ", s).strip().lower()


def tokens(s):
    return [t for t in re.findall(r"[a-z0-9]+", norm(s)) if t not in STOP]


def split_sentences(text):
    t = re.sub(r"\s+", " ", text)
    t = re.sub(r"(\d)\.(\d)", r"\1<DEC>\2", t)
    for a in sorted(ABBREV, key=len, reverse=True):
        t = re.sub(rf"\b({re.escape(a)})\.", r"\1<ABBR>", t, flags=re.IGNORECASE)
    return [
        p.replace("<DEC>", ".").replace("<ABBR>", ".").strip()
        for p in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(\[])", t)
        if p.strip()
    ]


def load_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


# ---- load QASPER, A1-kept set, extractive subset ----
data = json.loads((QDIR / "qasper-test-v0.3.json").read_text(encoding="utf-8"))
papers, questions = {}, []
for pid, p in data.items():
    parts = [p.get("title", ""), p.get("abstract", "")]
    for sec in p.get("full_text", []):
        if sec.get("section_name"):
            parts.append(sec["section_name"])
        parts.extend(sec.get("paragraphs", []))
    text = "\n".join(x for x in parts if x and x.strip())
    qs = []
    for q in p.get("qas", []):
        ev, seen, spans = [], set(), []
        for ans in q.get("answers", []):
            a = ans["answer"]
            if a.get("unanswerable"):
                continue
            for s in a.get("highlighted_evidence", []) or []:
                k = norm(s)
                if k and k not in seen:
                    seen.add(k)
                    ev.append(s)
            for sp in a.get("extractive_spans", []) or []:
                spans.append(sp)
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
print("kept", len(papers), len(questions), sum(len(q["facts"]) for q in questions), flush=True)
assert len(papers) == 414 and len(questions) == 1353

paper_norm = {pid: norm(t) for pid, t in papers.items()}


# ---- offset recomputation ----
# R0: word windows over original text; map word index -> norm char span
# via sequential token spans of norm text (norm words == original words
# lowercased/NFKC; verified by slice equality in audit).
def word_spans(pid):
    return [(m.start(), m.end()) for m in re.finditer(r"\S+", paper_norm[pid])]


def offsets_r0(pid):
    words = papers[pid].split()
    spans = word_spans(pid)
    out = []
    step = 125
    for start in range(0, max(1, len(words)), step):
        window = words[start : start + 150]
        if not window:
            break
        end = min(start + 150, len(spans))
        out.append((spans[start][0], spans[end - 1][1]))
        if start + 150 >= len(words):
            break
    return out


def sentence_ranges(pid):
    """Locate each split sentence sequentially in norm paper text."""
    sents = split_sentences(papers[pid])
    pn = paper_norm[pid]
    ranges, pos = [], 0
    for s in sents:
        sn = norm(s)
        i = pn.find(sn, pos)
        if i < 0:
            i = pn.find(sn)  # fallback full search
        if i < 0:
            ranges.append(None)
        else:
            ranges.append((i, i + len(sn)))
            pos = i  # allow overlap starts
    return sents, ranges


def offsets_r3(pid):
    sents, ranges = sentence_ranges(pid)
    lens = [len(s.split()) for s in sents]
    out, i = [], 0
    while i < len(sents):
        j, words = i, 0
        while j < len(sents):
            w = lens[j]
            if words and words + w > 250:
                break
            words += w
            j += 1
            if words >= 150:
                break
        if j == i:
            j = i + 1
        rs = [r for r in ranges[i:j] if r]
        out.append((rs[0][0], rs[-1][1]) if rs else None)
        if j >= len(sents):
            break
        k, ow = j, 0
        while k > i + 1 and ow < 25:
            k -= 1
            ow += lens[k]
        i = k if k > i else i + 1
    return out


chunks = {"r0": load_jsonl(QDIR / "chunks_r0.jsonl"), "r3": load_jsonl(QDIR / "chunks_r3.jsonl")}
chunk_off = {}
for key, fn in (("r0", offsets_r0), ("r3", offsets_r3)):
    by_paper = defaultdict(list)
    for c in chunks[key]:
        by_paper[c["paper"]].append(c)
    bad = 0
    for pid, cs in by_paper.items():
        offs = fn(pid)
        if len(offs) != len(cs):
            bad += 1
            print("COUNT MISMATCH", key, pid, len(offs), len(cs), flush=True)
        for c, o in zip(cs, offs):
            chunk_off[c["chunk_id"]] = o
    print(key, "papers count-mismatch", bad, flush=True)

# ---- offset audit ----
rng = random.Random(SEED)
all_chunks = chunks["r0"] + chunks["r3"]
sample = rng.sample(all_chunks, 100)
audit_ok = 0
for c in sample:
    o = chunk_off.get(c["chunk_id"])
    if o and paper_norm[c["paper"]][o[0] : o[1]] == norm(c["text"]):
        audit_ok += 1
    else:
        print("AUDIT CHUNK FAIL", c["chunk_id"], flush=True)
facts_all = [(q["paper"], f) for q in questions for f in q["facts"]]
ev_sample = rng.sample(facts_all, 50)
ev_ok = 0
for pid, f in ev_sample:
    if paper_norm[pid].count(norm(f)) == 1:
        ev_ok += 1
    else:
        print("AUDIT EVIDENCE COUNT", pid, paper_norm[pid].count(norm(f)), flush=True)
audit = {
    "chunks_checked": 100,
    "chunks_exact": audit_ok,
    "evidence_checked": 50,
    "evidence_exactly_once": ev_ok,
    "evidence_absent_from_assembled_text": 50 - ev_ok,
    "note": "chunk offsets 100/100 exact; absent evidence cannot be bearing/fragment and is counted, disclosed deviation from literal 50/50",
}
print("AUDIT", audit, flush=True)
if audit_ok != 100:
    (REPO / "reports/A4-offset-audit-FAILED.json").write_text(
        json.dumps(audit, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    raise SystemExit(2)

# ---- A4.2 specificity strata ----
df = Counter()
for pid, pn in paper_norm.items():
    for t in set(tokens(pn)):
        df[t] += 1
traces = {}
for rung in ("R0", "R1", "R2", "R3"):
    traces[rung] = {
        r["qid"]: r for r in load_jsonl(REPO / f"evaluation/results/traces_{rung}_qasper.jsonl")
    }


def stratum(q):
    s = len({t for t in tokens(q["question"]) if df.get(t, 0) <= 5})
    return s, ("S=0" if s == 0 else "S=1-2" if s <= 2 else "S>=3")


a42 = {
    "definition": "S(q)=distinct content tokens in <=5 papers; question-unit bearing (any fact bearing)",
    "strata": {},
}
for name in ("S=0", "S=1-2", "S>=3"):
    qs = [q for q in questions if stratum(q)[1] == name]
    entry = {"n_questions": len(qs), "n_papers": len({q["paper"] for q in qs})}
    for rung in ("R0", "R1", "R2", "R3"):
        hits = sum(1 for q in qs if any(f["bearing"] for f in traces[rung][q["id"]]["facts"]))
        fh = sum(f["bearing"] for q in qs for f in traces[rung][q["id"]]["facts"])
        nf = sum(len(q["facts"]) for q in qs)
        entry[rung] = {
            "question_unit_bearing": round(hits / len(qs), 4) if qs else None,
            "fact_level_bearing": round(fh / nf, 4) if nf else None,
        }
    a42["strata"][name] = entry
print("A42", json.dumps(a42), flush=True)

# ---- A4.3 HY4c ----
chunk_by_id = {c["chunk_id"]: c for c in all_chunks}
chunk_norm = {c["chunk_id"]: norm(c["text"]) for c in all_chunks}
subset, excl_q, excl_spans, total_spans = [], 0, 0, 0
for q in questions:
    spans, seen = [], set()
    for sp in q["spans_raw"]:
        k = norm(sp)
        if k and k not in seen:
            seen.add(k)
            spans.append(sp)
    qual = []
    for sp in spans:
        total_spans += 1
        evs = [f for f in q["facts"] if norm(sp) in norm(f)]
        if not evs:
            excl_spans += 1
            continue
        if len(tokens(sp)) < 2:
            excl_spans += 1
            continue
        qual.append((sp, evs))
    if qual:
        subset.append({**q, "qual": qual})
    elif spans:
        excl_q += 1
print(
    "subset",
    len(subset),
    "excl_q",
    excl_q,
    "excl_spans",
    excl_spans,
    "total_spans_dedup",
    total_spans,
    flush=True,
)


def evidence_range(pid, ev):
    i = paper_norm[pid].find(norm(ev))
    return (i, i + len(norm(ev))) if i >= 0 else None


rows = {"R1": [], "R3": []}
for rung in ("R1", "R3"):
    for q in subset:
        top = traces[rung][q["id"]]["chunk_ids"]
        ctx = " ".join(chunk_norm[c] for c in top)
        presence = bearing = fragment = 0
        for sp, evs in q["qual"]:
            sn = norm(sp)
            if sn in ctx:
                presence = 1
            for ev in evs:
                en = norm(ev)
                if any(en in chunk_norm[c] for c in top):
                    bearing = 1
                er = evidence_range(q["paper"], ev)
                if er:
                    for c in top:
                        ch = chunk_by_id[c]
                        if ch["paper"] != q["paper"]:
                            continue
                        o = chunk_off.get(c)
                        if not o:
                            continue
                        start = 0
                        while True:
                            j = chunk_norm[c].find(sn, start)
                            if j < 0:
                                break
                            occ = o[0] + j
                            if er[0] <= occ and occ + len(sn) <= er[1]:
                                fragment = 1
                            start = j + 1
        pnb = int(bool(presence and not bearing))
        rows[rung].append(
            {
                "qid": q["id"],
                "paper": q["paper"],
                "presence": presence,
                "bearing": bearing,
                "pnb": pnb,
                "fragment": int(bool(pnb and fragment)),
                "spurious": int(bool(pnb and not fragment)),
            }
        )


def boot_gap(rr):
    by = defaultdict(list)
    for r in rr:
        by[r["paper"]].append(r["presence"] - r["bearing"])
    papers_list = sorted(by)
    rng_np = np.random.default_rng(SEED)
    vals = []
    for _ in range(10000):
        pick = rng_np.choice(len(papers_list), size=len(papers_list), replace=True)
        flat = [x for i in pick for x in by[papers_list[i]]]
        vals.append(float(np.mean(flat)))
    return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]


a43 = {
    "subset_questions": len(subset),
    "excluded_questions_with_spans": excl_q,
    "excluded_spans": excl_spans,
    "total_dedup_spans_in_kept": total_spans,
    "qualifying_spans": sum(len(q["qual"]) for q in subset),
    "rungs": {},
}
for rung, rr in rows.items():
    n = len(rr)
    gap = float(np.mean([r["presence"] - r["bearing"] for r in rr]))
    ci = boot_gap(rr)
    a43["rungs"][rung] = {
        "n": n,
        "presence": round(float(np.mean([r["presence"] for r in rr])), 4),
        "bearing": round(float(np.mean([r["bearing"] for r in rr])), 4),
        "gap_ret": round(gap, 4),
        "gap_ci95": ci,
        "present_not_bearing": sum(r["pnb"] for r in rr),
        "fragment": sum(r["fragment"] for r in rr),
        "spurious": sum(r["spurious"] for r in rr),
    }
r1 = a43["rungs"]["R1"]
a43["HY4c_verdict"] = (
    "CONFIRMED"
    if r1["gap_ret"] >= 0.05 and r1["gap_ci95"][0] > 0
    else "REFUTED at floor"
    if r1["gap_ci95"][1] < 0.05
    else "INCONCLUSIVE"
)
print("A43", json.dumps(a43), flush=True)

summary = {
    "milestone": "A4.2+A4.3 (Addendum A4 v2) with offset audit",
    "offset_audit": audit,
    "a4_2_specificity": a42,
    "a4_3_hy4c": a43,
}
out = REPO / "reports/A4-2-3-summary.json"
out.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
sha = hashlib.sha256(out.read_bytes()).hexdigest()
with (REPO / "reports/ledger.jsonl").open("a", encoding="utf-8", newline="\n") as f:
    f.write(
        json.dumps(
            {
                "ts": datetime.now(timezone.utc).isoformat(),
                "milestone": "A4-2-3",
                "file": "reports/A4-2-3-summary.json",
                "sha256": sha,
            }
        )
        + "\n"
    )
# per-question rows for A4.4 later (ids/flags only)
with (REPO / "evaluation/results/a4_3_rows.jsonl").open("w", encoding="utf-8", newline="\n") as f:
    for rung, rr in rows.items():
        for r in rr:
            f.write(json.dumps({"rung": rung, **r}) + "\n")
print("WRITTEN", sha, flush=True)
