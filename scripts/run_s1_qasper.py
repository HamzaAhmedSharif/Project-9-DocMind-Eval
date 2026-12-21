"""S1-S3 QASPER replication per Addendum A1 (committed 3026b75 before
any QASPER result). Global retrieval across all papers, matching the
sealed HOLD pipeline exactly (p9-e3-r2.py run_set / p9-e4-r3.py):
R0 dense top10; R1 dense top25 -> batch-1 rerank top10; R2 dense+BM25
top25 RRF k=60 pool25 -> rerank; R3 sentence-aligned chunks + R2 pipe.
Resumable per-question progress; caches under B:\\p9\\qasper\\."""

import hashlib
import json
import math
import re
import time
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import onnxruntime as ort
import torch
from tokenizers import Tokenizer
from transformers import AutoModel

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
MODEL = Path(
    r"A:\HDD\Work\VS Code - Python\GitHub\Project-7-DocMind-Service"
    r"\models\Xenova\ms-marco-MiniLM-L-6-v2"
)
SNAP = (
    r"C:\Users\ha684\.cache\huggingface\hub"
    r"\models--sentence-transformers--all-MiniLM-L6-v2\snapshots"
    r"\1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
)
QDIR = Path(r"B:\p9\qasper")
SEED = 20261211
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
STOP = set(
    [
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
    ]
)
t0 = time.time()


def log(*a):
    print(f"[{time.time() - t0:8.1f}s]", *a, flush=True)


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("\u2010", "-").replace("\u2011", "-").replace("\u00ad", "")
    return re.sub(r"\s+", " ", s).strip().lower()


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


def tokens(s):
    return [t for t in re.findall(r"[a-z0-9]+", norm(s)) if t not in STOP]


# ---------- build set (counts recorded before retrieval) ----------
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
        ev = []
        seen = set()
        for ans in q.get("answers", []):
            a = ans["answer"]
            if a.get("unanswerable"):
                continue
            for s in a.get("highlighted_evidence", []) or []:
                key = norm(s or "")
                if key and key not in seen:
                    seen.add(key)
                    ev.append(s)
        if ev:
            qs.append(
                {"id": q["question_id"], "paper": pid, "question": q["question"], "facts": ev}
            )
    if qs:
        papers[pid] = text
        questions.extend(qs)
counts = {
    "papers_total": len(data),
    "papers_kept": len(papers),
    "questions_total": sum(len(p.get("qas", [])) for p in data.values()),
    "questions_kept": len(questions),
    "facts_dedup": sum(len(q["facts"]) for q in questions),
}
log("COUNTS", counts)


def chunk_window(pid, text, size=150, overlap=25):
    words = text.split()
    step = size - overlap
    chunks = []
    for start in range(0, max(1, len(words)), step):
        window = words[start : start + size]
        if not window:
            break
        chunks.append({"chunk_id": f"{pid}#{len(chunks)}", "paper": pid, "text": " ".join(window)})
        if start + size >= len(words):
            break
    return chunks


def chunk_aligned(pid, text, target=150, overlap=25, hard_max=250):
    sents = [(s, len(s.split())) for s in split_sentences(text)]
    chunks, oversize = [], 0
    i = 0
    while i < len(sents):
        j, words = i, 0
        while j < len(sents):
            w = sents[j][1]
            if words and words + w > hard_max:
                break
            words += w
            j += 1
            if words >= target:
                break
        if j == i:
            j, words = i + 1, sents[i][1]
        if words > hard_max:
            oversize += 1
        chunks.append(
            {
                "chunk_id": f"{pid}#r3-{len(chunks)}",
                "paper": pid,
                "text": " ".join(s[0] for s in sents[i:j]),
            }
        )
        if j >= len(sents):
            break
        k, ow = j, 0
        while k > i + 1 and ow < overlap:
            k -= 1
            ow += sents[k][1]
        i = k if k > i else i + 1
    return chunks, oversize


_model = None


def embed(texts, label):
    global _model
    t = Tokenizer.from_file(SNAP + r"\tokenizer.json")
    t.enable_truncation(max_length=256)
    t.enable_padding(pad_id=0, pad_token="[PAD]")
    if _model is None:
        _model = AutoModel.from_pretrained(SNAP).eval()
    vecs = []
    for s in range(0, len(texts), 64):
        enc = t.encode_batch(texts[s : s + 64])
        ids = torch.tensor([e.ids for e in enc])
        mask = torch.tensor([e.attention_mask for e in enc])
        with torch.no_grad():
            out = _model(input_ids=ids, attention_mask=mask).last_hidden_state
        m = mask.unsqueeze(-1).float()
        vecs.append(((out * m).sum(1) / m.sum(1)).numpy())
        if s % 3200 == 0:
            log("embed", label, s, "/", len(texts))
    return np.vstack(vecs).astype(np.float32)


def get_chunks_emb(name, builder):
    cf, ef = QDIR / f"chunks_{name}.jsonl", QDIR / f"emb_{name}.npy"
    if cf.exists() and ef.exists():
        chunks = [json.loads(l) for l in cf.read_text(encoding="utf-8").splitlines() if l.strip()]
        emb = np.load(ef)
        if len(chunks) == len(emb):
            log(name, "cache", len(chunks))
            return chunks, emb
    chunks, over = builder()
    emb = embed([c["text"] for c in chunks], name)
    cf.write_text(
        "\n".join(json.dumps(c, ensure_ascii=False) for c in chunks) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    np.save(ef, emb)
    log(name, "built", len(chunks), "oversize", over)
    return chunks, emb


def build_r0():
    chunks = []
    for pid, text in papers.items():
        chunks += chunk_window(pid, text)
    return chunks, 0


def build_r3():
    chunks, over = [], 0
    for pid, text in papers.items():
        c, o = chunk_aligned(pid, text)
        chunks += c
        over += o
    return chunks, over


chunks0, emb0 = get_chunks_emb("r0", build_r0)
chunks3, emb3 = get_chunks_emb("r3", build_r3)
qf = QDIR / "emb_questions.npy"
if qf.exists() and len(np.load(qf)) == len(questions):
    qemb = np.load(qf)
else:
    qemb = embed([q["question"] for q in questions], "questions")
    np.save(qf, qemb)
log("embeddings ready", emb0.shape, emb3.shape, qemb.shape)


class BM25:
    """Same formula as sealed HOLD; inverted index for scale."""

    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.lens = np.array([len(d) for d in docs], dtype=float)
        self.avg = self.lens.mean()
        self.post = defaultdict(list)
        df = Counter()
        for i, d in enumerate(docs):
            for t, f in Counter(d).items():
                self.post[t].append((i, f))
                df[t] += 1
        n = len(docs)
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}
        self.n = n

    def scores(self, query):
        out = np.zeros(self.n)
        for t in set(tokens(query)):
            if t not in self.idf:
                continue
            for i, f in self.post[t]:
                out[i] += (
                    self.idf[t]
                    * f
                    * (self.k1 + 1)
                    / (f + self.k1 * (1 - self.b + self.b * self.lens[i] / self.avg))
                )
        return out


tok = Tokenizer.from_file(str(MODEL / "tokenizer.json"))
tok.enable_truncation(max_length=512)
opts = ort.SessionOptions()
opts.enable_cpu_mem_arena = False
sess = ort.InferenceSession(
    str(MODEL / "onnx/model_quantized.onnx"), sess_options=opts, providers=["CPUExecutionProvider"]
)
inputs = [e.name for e in sess.get_inputs()]


def rerank1(question, texts):
    scores = []
    for text in texts:
        e = tok.encode(question, text)
        arrays = {
            "input_ids": np.array([e.ids], dtype=np.int64),
            "attention_mask": np.array([e.attention_mask], dtype=np.int64),
            "token_type_ids": np.array([e.type_ids], dtype=np.int64),
        }
        feed = {n: arrays[n] for n in inputs if n in arrays}
        logits = np.asarray(sess.run(None, feed)[0], dtype=np.float64)
        scores.append(float(logits[0, 0]))
    return scores


class Index:
    def __init__(self, chunks, emb):
        self.chunks = chunks
        self.norms = [norm(c["text"]) for c in chunks]
        en = emb / np.linalg.norm(emb, axis=1, keepdims=True)
        qn = qemb / np.linalg.norm(qemb, axis=1, keepdims=True)
        self.sims = qn @ en.T
        self.bm = BM25([tokens(c["text"]) for c in chunks])


idx0 = Index(chunks0, emb0)
log("index r0 ready")
idx3 = Index(chunks3, emb3)
log("index r3 ready")


def hybrid_pool(idx, qi, question):
    dense_pool = list(np.argsort(-idx.sims[qi], kind="stable")[:25])
    bm_pool = list(np.argsort(-idx.bm.scores(question), kind="stable")[:25])
    rrf = {}
    for rank, i in enumerate(dense_pool, 1):
        rrf[i] = rrf.get(i, 0) + 1 / (60 + rank)
    for rank, i in enumerate(bm_pool, 1):
        rrf[i] = rrf.get(i, 0) + 1 / (60 + rank)
    dense_rank = {i: r for r, i in enumerate(dense_pool)}
    pool = sorted(rrf, key=lambda i: (-rrf[i], dense_rank.get(i, 999)))[:25]
    return dense_pool, pool


def score_rung(idx, pool, top, facts_norm):
    ctx = " ".join(idx.norms[i] for i in top)
    rows = []
    for fn in facts_norm:
        rank = next((r + 1 for r, i in enumerate(top) if fn in idx.norms[i]), None)
        rows.append(
            {
                "presence": int(fn in ctx),
                "bearing": int(rank is not None),
                "pool_bearing": int(any(fn in idx.norms[i] for i in pool)),
                "bearing_rank": rank,
            }
        )
    return rows


prog_path = QDIR / "progress.jsonl"
done = {}
if prog_path.exists():
    for l in prog_path.read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            done[r["qid"]] = r
log("progress already done", len(done))

with prog_path.open("a", encoding="utf-8", newline="\n") as pf:
    for qi, q in enumerate(questions):
        if q["id"] in done:
            continue
        facts_norm = [norm(f) for f in q["facts"]]
        dense_pool = list(np.argsort(-idx0.sims[qi], kind="stable")[:25])
        _, pool2 = hybrid_pool(idx0, qi, q["question"])
        _, pool3 = hybrid_pool(idx3, qi, q["question"])
        s1 = rerank1(q["question"], [chunks0[i]["text"] for i in dense_pool])
        top1 = [dense_pool[i] for i in sorted(range(25), key=lambda i: -s1[i])[:10]]
        s2 = rerank1(q["question"], [chunks0[i]["text"] for i in pool2])
        top2 = [pool2[i] for i in sorted(range(len(pool2)), key=lambda i: -s2[i])[:10]]
        s3 = rerank1(q["question"], [chunks3[i]["text"] for i in pool3])
        top3 = [pool3[i] for i in sorted(range(len(pool3)), key=lambda i: -s3[i])[:10]]
        rungs = {
            "R0": (
                idx0,
                dense_pool,
                dense_pool[:10],
                [float(idx0.sims[qi][i]) for i in dense_pool[:10]],
            ),
            "R1": (idx0, dense_pool, top1, [float(s1[dense_pool.index(i)]) for i in top1]),
            "R2": (idx0, pool2, top2, [float(s2[pool2.index(i)]) for i in top2]),
            "R3": (idx3, pool3, top3, [float(s3[pool3.index(i)]) for i in top3]),
        }
        rec = {"qid": q["id"], "paper": q["paper"], "rungs": {}}
        for rung, (idx, pool, top, scores) in rungs.items():
            rec["rungs"][rung] = {
                "chunk_ids": [idx.chunks[i]["chunk_id"] for i in top],
                "pool_chunk_ids": [idx.chunks[i]["chunk_id"] for i in pool],
                "scores": [round(s, 6) for s in scores],
                "facts": score_rung(idx, pool, top, facts_norm),
            }
        pf.write(json.dumps(rec) + "\n")
        pf.flush()
        done[q["id"]] = rec
        if qi % 50 == 0:
            log("q", qi, "/", len(questions))
log("retrieval done", len(done))

# ---------- aggregate: unit question, clustered by paper ----------
RUNGS = ["R0", "R1", "R2", "R3"]
qrows = []
for q in questions:
    rec = done[q["id"]]
    row = {"qid": q["id"], "paper": q["paper"]}
    for rung in RUNGS:
        fr = rec["rungs"][rung]["facts"]
        row[f"{rung}_presence"] = float(np.mean([x["presence"] for x in fr]))
        row[f"{rung}_bearing"] = float(np.mean([x["bearing"] for x in fr]))
        row[f"{rung}_gap"] = row[f"{rung}_presence"] - row[f"{rung}_bearing"]
    row["d_hy1b"] = row["R2_bearing"] - row["R1_bearing"]
    row["d_hy3b"] = row["R3_bearing"] - row["R2_bearing"]
    row["d_hy3b_presence"] = row["R3_presence"] - row["R2_presence"]
    qrows.append(row)

papers_list = sorted({r["paper"] for r in qrows})
pidx = {p: i for i, p in enumerate(papers_list)}
metrics = [k for k in qrows[0] if k not in ("qid", "paper")]
S = np.zeros((len(papers_list), len(metrics)))
N = np.zeros(len(papers_list))
for r in qrows:
    i = pidx[r["paper"]]
    N[i] += 1
    for j, m in enumerate(metrics):
        S[i, j] += r[m]
rng = np.random.default_rng(SEED)
W = rng.multinomial(len(papers_list), [1 / len(papers_list)] * len(papers_list), size=10000)
boot_vals = (W @ S) / (W @ N)[:, None]
summary = {
    "counts": counts,
    "chunks": {"R0_R1_R2": len(chunks0), "R3": len(chunks3)},
    "unit": "question (mean over facts), clustered by paper",
    "bootstrap": "paired paper-cluster, 10000, seed 20261211",
    "scoping": "global across all papers (matches sealed HOLD)",
}
for j, m in enumerate(metrics):
    summary[m] = {
        "point": round(float(S[:, j].sum() / N.sum()), 4),
        "ci95": [
            round(float(np.percentile(boot_vals[:, j], 2.5)), 4),
            round(float(np.percentile(boot_vals[:, j], 97.5)), 4),
        ],
    }
for rung in RUNGS:
    hits_p = sum(x["presence"] for q in questions for x in done[q["id"]]["rungs"][rung]["facts"])
    hits_b = sum(x["bearing"] for q in questions for x in done[q["id"]]["rungs"][rung]["facts"])
    summary[rung + "_fact_hits"] = {
        "presence": int(hits_p),
        "bearing": int(hits_b),
        "n_facts": counts["facts_dedup"],
    }


def verdict(point, ci, floor=0.03):
    if ci[0] > 0 and point >= floor:
        return "CONFIRMED"
    if ci[1] < floor:
        return "REFUTED at the pre-registered floor"
    return "INCONCLUSIVE"


summary["HY1b"] = verdict(summary["d_hy1b"]["point"], summary["d_hy1b"]["ci95"])
v3 = verdict(summary["d_hy3b"]["point"], summary["d_hy3b"]["ci95"])
if v3 == "CONFIRMED" and summary["d_hy3b_presence"]["ci95"][0] <= -0.03:
    v3 = "CONFIRMED WITH PRESENCE COST"
summary["HY3b"] = v3
g = summary["R1_gap"]
summary["HY4b"] = (
    "CONFIRMED"
    if g["point"] >= 0.05 and g["ci95"][0] > 0
    else "REFUTED at the pre-registered floor"
    if g["ci95"][1] < 0.05
    else "INCONCLUSIVE"
)

# ---------- S3 pool metrics (secondary, fact-level) ----------
pool_metrics = {}
for rung in RUNGS:
    fr = [x for q in questions for x in done[q["id"]]["rungs"][rung]["facts"]]
    pool_b = float(np.mean([x["pool_bearing"] for x in fr]))
    top_b = float(np.mean([x["bearing"] for x in fr]))
    mrr = float(np.mean([1 / x["bearing_rank"] if x["bearing_rank"] else 0 for x in fr]))
    ranks = [x["bearing_rank"] for x in fr if x["bearing_rank"]]
    pool_metrics[rung] = {
        "recall25_pool_bearing": round(pool_b, 4),
        "top10_bearing": round(top_b, 4),
        "reranker_loss": round(pool_b - top_b, 4),
        "bearing_mrr_top10": round(mrr, 4),
        "mean_bearing_rank_when_present": round(float(np.mean(ranks)), 3) if ranks else None,
    }
summary["S3_pool_metrics_secondary"] = pool_metrics


# ---------- S2 cut rate ----------
def cut_rate(paper_texts, facts_by_paper, chunker):
    cut = whole = absent = 0
    for pid, facts in facts_by_paper.items():
        text_norm = norm(paper_texts[pid])
        cnorms = [norm(c["text"]) for c in chunker(pid, paper_texts[pid])]
        for fn in facts:
            if fn not in text_norm:
                absent += 1
            elif any(fn in cn for cn in cnorms):
                whole += 1
            else:
                cut += 1
    denom = cut + whole
    return {
        "cut": cut,
        "whole_in_one_chunk": whole,
        "not_in_paper_text": absent,
        "cut_rate": round(cut / denom, 4) if denom else None,
    }


q_facts = defaultdict(list)
for q in questions:
    q_facts[q["paper"]].extend(norm(f) for f in q["facts"])
s2 = {
    "definition": "evidence in paper text but in no single chunk / evidence in paper text",
    "qasper_R0_150w": cut_rate(papers, q_facts, lambda p, t: chunk_window(p, t, 150)),
    "qasper_R3_aligned": cut_rate(papers, q_facts, lambda p, t: chunk_aligned(p, t)[0]),
    "qasper_sweep_exploratory": {
        f"{s}w": cut_rate(papers, q_facts, lambda p, t, s=s: chunk_window(p, t, s))
        for s in (100, 200, 250)
    },
}
# HOLD cut rate from corpus PDFs + annotations
try:
    from pypdf import PdfReader

    manifest = json.loads(
        (REPO / "evaluation/frozen/heldout_manifest.json").read_text(encoding="utf-8")
    )
    hold_texts, hold_facts = {}, defaultdict(list)
    ann = [
        json.loads(l)
        for l in (REPO / "evaluation/annotations/evidence_sentences.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if l.strip()
    ]
    qpaper = {}
    for l in (
        (REPO / "evaluation/frozen/holdout_questions.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
    ):
        if l.strip():
            r = json.loads(l)
            qpaper[r["id"]] = r["paper_id"]
    for a in ann:
        qid = a["fact_id"].split("#")[0]
        if qid in qpaper and a.get("sentence"):
            hold_facts[qpaper[qid]].append(norm(a["sentence"]))
    for p in manifest["papers"]:
        pdf = REPO / "corpus" / f"{p['arxiv_id']}.pdf"
        hold_texts[p["arxiv_id"]] = "\n".join(
            (pg.extract_text() or "") for pg in PdfReader(str(pdf)).pages
        )
    s2["hold_R0_150w"] = cut_rate(hold_texts, hold_facts, lambda p, t: chunk_window(p, t, 150))
    s2["hold_R3_aligned"] = cut_rate(hold_texts, hold_facts, lambda p, t: chunk_aligned(p, t)[0])
    s2["hold_sweep_exploratory"] = {
        f"{s}w": cut_rate(hold_texts, hold_facts, lambda p, t, s=s: chunk_window(p, t, s))
        for s in (100, 200, 250)
    }
except Exception as e:  # noqa: BLE001
    s2["hold_error"] = repr(e)
summary["S2_cut_rate_secondary"] = s2
log("summary", json.dumps(summary)[:2000])

# ---------- seal traces (ids/scores/flags only, no chunk text) ----------
out_dir = REPO / "evaluation/results"
for rung in RUNGS:
    p = out_dir / f"traces_{rung}_qasper.jsonl"
    lines = []
    for q in questions:
        r = done[q["id"]]["rungs"][rung]
        lines.append(
            json.dumps(
                {
                    "qid": q["id"],
                    "paper_id": q["paper"],
                    "rung": rung,
                    "set": "qasper-test-v0.3",
                    "chunk_ids": r["chunk_ids"],
                    "pool_chunk_ids": r["pool_chunk_ids"],
                    "scores": r["scores"],
                    "facts": r["facts"],
                }
            )
        )
    p.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    summary.setdefault("trace_sha256", {})[rung] = digest
    with (REPO / "reports/ledger.jsonl").open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(
            json.dumps(
                {
                    "ts": datetime.now(timezone.utc).isoformat(),
                    "milestone": "S1-QASPER",
                    "rung": rung,
                    "set": "qasper",
                    "file": str(p.relative_to(REPO)),
                    "sha256": digest,
                }
            )
            + "\n"
        )
    log(rung, "traces sha256", digest[:16])
(REPO / "reports/S1-qasper-summary.json").write_text(
    json.dumps(summary, indent=1), encoding="utf-8", newline="\n"
)
log("S1 QASPER DONE")
print(json.dumps(summary, indent=1), flush=True)
