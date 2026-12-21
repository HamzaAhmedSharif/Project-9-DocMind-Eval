"""A2 quality ladder per Addendum A2 (committed c4555fc before any A2
result). R4 bge-small embedder, R5 bge-reranker-base batch-1,
R6 HyDE qwen3:8b. QASPER primary, HOLD secondary descriptive.
Resumable per-question progress under B:\\p9\\qasper\\."""

import hashlib
import json
import math
import re
import time
import unicodedata
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import onnxruntime as ort
import torch
from tokenizers import Tokenizer
from transformers import AutoModel, AutoModelForSequenceClassification, AutoTokenizer

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
MODEL = Path(
    r"A:\HDD\Work\VS Code - Python\GitHub\Project-7-DocMind-Service"
    r"\models\Xenova\ms-marco-MiniLM-L-6-v2"
)
QDIR = Path(r"B:\p9\qasper")
SEED = 20261211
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


def tokens(s):
    return [t for t in re.findall(r"[a-z0-9]+", norm(s)) if t not in STOP]


# ---------- sets ----------
data = json.loads((QDIR / "qasper-test-v0.3.json").read_text(encoding="utf-8"))
q_questions = []
for pid, p in data.items():
    for q in p.get("qas", []):
        ev, seen = [], set()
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
            q_questions.append(
                {"id": q["question_id"], "paper": pid, "question": q["question"], "facts": ev}
            )
log("qasper questions", len(q_questions), "facts", sum(len(q["facts"]) for q in q_questions))

hold_q = []
ann = {}
for l in (
    (REPO / "evaluation/annotations/evidence_sentences.jsonl")
    .read_text(encoding="utf-8")
    .splitlines()
):
    if l.strip():
        a = json.loads(l)
        ann[a["fact_id"]] = a.get("sentence", "")
for l in (
    (REPO / "evaluation/frozen/holdout_questions.jsonl").read_text(encoding="utf-8").splitlines()
):
    if not l.strip():
        continue
    r = json.loads(l)
    if not r.get("answerable", True):
        continue
    facts = []
    for i, kf in enumerate(r.get("key_facts", [])):
        sent = ann.get(f"{r['id']}#{i}", "")
        facts.append({"accept": kf.get("accept", []), "sentence": sent})
    hold_q.append(
        {"id": r["id"], "paper": r["paper_id"], "question": r["question"], "facts": facts}
    )
log("hold questions", len(hold_q), "facts", sum(len(q["facts"]) for q in hold_q))


def load_chunks(path):
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


q_chunks = load_chunks(QDIR / "chunks_r3.jsonl")
h_chunks = load_chunks(REPO / "corpus/chunks_r3.jsonl")
log("chunks qasper", len(q_chunks), "hold", len(h_chunks))

# ---------- models ----------
dev = "cuda" if torch.cuda.is_available() else "cpu"
log("device", dev)
bge_tok = AutoTokenizer.from_pretrained(
    r"C:\Users\ha684\.cache\huggingface\hub\models--BAAI--bge-small-en-v1.5\snapshots\5c38ec7c405ec4b44b94cc5a9bb96e735b38267a"
)
bge = (
    AutoModel.from_pretrained(
        r"C:\Users\ha684\.cache\huggingface\hub\models--BAAI--bge-small-en-v1.5\snapshots\5c38ec7c405ec4b44b94cc5a9bb96e735b38267a"
    )
    .to(dev)
    .eval()
)
BGE_QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


def bge_embed(texts, is_query=False, label=""):
    vecs = []
    for s in range(0, len(texts), 64):
        batch = texts[s : s + 64]
        if is_query:
            batch = [BGE_QUERY_PREFIX + t for t in batch]
        enc = bge_tok(batch, padding=True, truncation=True, max_length=512, return_tensors="pt")
        enc = {k: v.to(dev) for k, v in enc.items()}
        with torch.no_grad():
            out = bge(**enc).last_hidden_state[:, 0]
        vecs.append(torch.nn.functional.normalize(out, dim=-1).cpu().numpy())
        if s % 3200 == 0:
            log("bge embed", label, s, "/", len(texts))
    return np.vstack(vecs).astype(np.float32)


def cached_embed(name, texts, is_query=False):
    f = QDIR / name
    if f.exists() and len(np.load(f)) == len(texts):
        log("cache", name)
        return np.load(f)
    emb = bge_embed(texts, is_query=is_query, label=name)
    np.save(f, emb)
    return emb


q_emb = cached_embed("emb_r3_bge.npy", [c["text"] for c in q_chunks])
h_emb = cached_embed("emb_hold_r3_bge.npy", [c["text"] for c in h_chunks])
q_qemb = cached_embed("emb_questions_bge.npy", [q["question"] for q in q_questions], True)
h_qemb = cached_embed("emb_hold_questions_bge.npy", [q["question"] for q in hold_q], True)
log("bge embeddings", q_emb.shape, h_emb.shape)

# MiniLM reranker (R4)
mtok = Tokenizer.from_file(str(MODEL / "tokenizer.json"))
mtok.enable_truncation(max_length=512)
opts = ort.SessionOptions()
opts.enable_cpu_mem_arena = False
sess = ort.InferenceSession(
    str(MODEL / "onnx/model_quantized.onnx"), sess_options=opts, providers=["CPUExecutionProvider"]
)
minputs = [e.name for e in sess.get_inputs()]


def rerank_minilm(question, texts):
    scores = []
    for text in texts:
        e = mtok.encode(question, text)
        arrays = {
            "input_ids": np.array([e.ids], dtype=np.int64),
            "attention_mask": np.array([e.attention_mask], dtype=np.int64),
            "token_type_ids": np.array([e.type_ids], dtype=np.int64),
        }
        feed = {n: arrays[n] for n in minputs if n in arrays}
        logits = np.asarray(sess.run(None, feed)[0], dtype=np.float64)
        scores.append(float(logits[0, 0]))
    return scores


# bge reranker (R5/R6) batch-1
rr_tok = AutoTokenizer.from_pretrained(r"B:\p9\models\bge-reranker-base")
rr = (
    AutoModelForSequenceClassification.from_pretrained(r"B:\p9\models\bge-reranker-base")
    .to(dev)
    .eval()
)


def rerank_bge(question, texts):
    scores = []
    for text in texts:
        enc = rr_tok(
            question, text, padding=True, truncation=True, max_length=512, return_tensors="pt"
        )
        enc = {k: v.to(dev) for k, v in enc.items()}
        with torch.no_grad():
            logit = rr(**enc).logits[0, 0]
        scores.append(float(logit.cpu()))
    return scores


class BM25:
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


class Index:
    def __init__(self, chunks, emb, qemb):
        self.chunks = chunks
        self.norms = [norm(c["text"]) for c in chunks]
        self.sims = qemb @ emb.T
        self.bm = BM25([tokens(c["text"]) for c in chunks])


def hybrid_pool(idx, sims_row, bm_query):
    dense_pool = list(np.argsort(-sims_row, kind="stable")[:25])
    bm_pool = list(np.argsort(-idx.bm.scores(bm_query), kind="stable")[:25])
    rrf = {}
    for rank, i in enumerate(dense_pool, 1):
        rrf[i] = rrf.get(i, 0) + 1 / (60 + rank)
    for rank, i in enumerate(bm_pool, 1):
        rrf[i] = rrf.get(i, 0) + 1 / (60 + rank)
    dense_rank = {i: r for r, i in enumerate(dense_pool)}
    return sorted(rrf, key=lambda i: (-rrf[i], dense_rank.get(i, 999)))[:25]


def score_qasper(idx, pool, top, facts_norm):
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


def score_hold(idx, pool, top, facts):
    ctx = " ".join(idx.norms[i] for i in top)
    rows = []
    for f in facts:
        pats = [a for a in f["accept"] if a]
        sent = norm(f["sentence"]) if f["sentence"] else ""
        presence = (
            int(any(re.search(p, ctx, re.IGNORECASE) for p in pats)) if pats else int(sent in ctx)
        )
        if sent:
            rank = next((r + 1 for r, i in enumerate(top) if sent in idx.norms[i]), None)
            pool_b = int(any(sent in idx.norms[i] for i in pool))
        else:
            rank, pool_b = None, 0
        rows.append(
            {
                "presence": presence,
                "bearing": int(rank is not None),
                "pool_bearing": pool_b,
                "bearing_rank": rank,
            }
        )
    return rows


# ---------- HyDE ----------
hyde_path = QDIR / "hyde.jsonl"
hyde = {}
if hyde_path.exists():
    for l in hyde_path.read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            hyde[r["qid"]] = r["passage"]
log("hyde cached", len(hyde))


def hyde_passage(question):
    prompt = (
        "Write a short passage from a scientific paper that would answer "
        "the following question. Write only the passage, 3-5 sentences.\n\n"
        f"Question: {question}\n\nPassage:"
    )
    body = json.dumps(
        {
            "model": "qwen3:8b",
            "prompt": prompt,
            "stream": False,
            "think": False,
            "options": {"temperature": 0, "seed": SEED, "num_predict": 200},
        }
    ).encode()
    req = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read())["response"].strip()


all_q = [("qasper", q) for q in q_questions] + [("hold", q) for q in hold_q]
with hyde_path.open("a", encoding="utf-8", newline="\n") as hf:
    for n, (sname, q) in enumerate(all_q):
        key = f"{sname}:{q['id']}"
        if key in hyde:
            continue
        passage = hyde_passage(q["question"])
        hyde[key] = passage
        hf.write(json.dumps({"qid": key, "passage": passage}) + "\n")
        hf.flush()
        if n % 50 == 0:
            log("hyde", n, "/", len(all_q))
log("hyde done", len(hyde))

q_hyde_texts = [q["question"] + " " + hyde[f"qasper:{q['id']}"] for q in q_questions]
h_hyde_texts = [q["question"] + " " + hyde[f"hold:{q['id']}"] for q in hold_q]
q_hyde_emb = cached_embed("emb_hyde_bge.npy", q_hyde_texts, True)
h_hyde_emb = cached_embed("emb_hold_hyde_bge.npy", h_hyde_texts, True)

q_idx = Index(q_chunks, q_emb, q_qemb)
h_idx = Index(h_chunks, h_emb, h_qemb)
log("indexes ready")

# ---------- run rungs, resumable ----------
prog_path = QDIR / "progress_a2.jsonl"
done = {}
if prog_path.exists():
    for l in prog_path.read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            done[r["key"]] = r
log("a2 progress done", len(done))

lat = defaultdict(list)


def run_set(sname, questions, idx, qemb, hyde_emb, hyde_texts, scorer):
    with prog_path.open("a", encoding="utf-8", newline="\n") as pf:
        for qi, q in enumerate(questions):
            key = f"{sname}:{q['id']}"
            if key in done:
                continue
            rec = {"key": key, "qid": q["id"], "paper": q["paper"], "set": sname, "rungs": {}}
            pool = hybrid_pool(idx, idx.sims[qi], q["question"])
            for rung, reranker in (("R4", rerank_minilm), ("R5", rerank_bge)):
                t = time.time()
                s = reranker(q["question"], [idx.chunks[i]["text"] for i in pool])
                lat[f"{sname}_{rung}"].append(time.time() - t)
                top = [pool[i] for i in sorted(range(len(pool)), key=lambda i: -s[i])[:10]]
                rec["rungs"][rung] = {
                    "chunk_ids": [idx.chunks[i]["chunk_id"] for i in top],
                    "pool_chunk_ids": [idx.chunks[i]["chunk_id"] for i in pool],
                    "scores": [round(float(s[pool.index(i)]), 6) for i in top],
                    "facts": scorer(idx, pool, top, q),
                }
            t = time.time()
            pool6 = hybrid_pool(
                idx,
                hyde_emb[qi] @ q_emb.T if sname == "qasper" else hyde_emb[qi] @ h_emb.T,
                hyde_texts[qi],
            )
            s6 = rerank_bge(q["question"], [idx.chunks[i]["text"] for i in pool6])
            lat[f"{sname}_R6"].append(time.time() - t)
            top6 = [pool6[i] for i in sorted(range(len(pool6)), key=lambda i: -s6[i])[:10]]
            rec["rungs"]["R6"] = {
                "chunk_ids": [idx.chunks[i]["chunk_id"] for i in top6],
                "pool_chunk_ids": [idx.chunks[i]["chunk_id"] for i in pool6],
                "scores": [round(float(s6[pool6.index(i)]), 6) for i in top6],
                "facts": scorer(idx, pool6, top6, q),
            }
            pf.write(json.dumps(rec) + "\n")
            pf.flush()
            done[key] = rec
            if qi % 50 == 0:
                log(sname, "q", qi, "/", len(questions))


run_set(
    "qasper",
    q_questions,
    q_idx,
    q_qemb,
    q_hyde_emb,
    q_hyde_texts,
    lambda idx, pool, top, q: score_qasper(idx, pool, top, [norm(f) for f in q["facts"]]),
)
run_set(
    "hold",
    hold_q,
    h_idx,
    h_qemb,
    h_hyde_emb,
    h_hyde_texts,
    lambda idx, pool, top, q: score_hold(idx, pool, top, q["facts"]),
)
log("retrieval done", len(done))


# ---------- aggregate ----------
# R3 baseline from sealed traces (qasper) / sealed HOLD traces
def sealed_bearing(path, questions):
    rows = {}
    for l in path.read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            rows[r["qid"]] = r
    out = {}
    for q in questions:
        r = rows[q["id"]]
        fr = r.get("facts")
        if fr is None:
            out[q["id"]] = None
        else:
            out[q["id"]] = float(np.mean([x["bearing"] for x in fr]))
    return out


q_r3 = sealed_bearing(REPO / "evaluation/results/traces_R3_qasper.jsonl", q_questions)


def aggregate(sname, questions, r3_map=None):
    qrows = []
    for q in questions:
        rec = done[f"{sname}:{q['id']}"]
        row = {"qid": q["id"], "paper": q["paper"]}
        for rung in ("R4", "R5", "R6"):
            fr = rec["rungs"][rung]["facts"]
            row[f"{rung}_bearing"] = float(np.mean([x["bearing"] for x in fr]))
            row[f"{rung}_presence"] = float(np.mean([x["presence"] for x in fr]))
        if r3_map is not None:
            row["R3_bearing"] = r3_map[q["id"]]
            row["d_hy7"] = row["R4_bearing"] - row["R3_bearing"]
        row["d_hy8"] = row["R5_bearing"] - row["R4_bearing"]
        row["d_hy9"] = row["R6_bearing"] - row["R5_bearing"]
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
    boot = (W @ S) / (W @ N)[:, None]
    out = {}
    for j, m in enumerate(metrics):
        out[m] = {
            "point": round(float(S[:, j].sum() / N.sum()), 4),
            "ci95": [
                round(float(np.percentile(boot[:, j], 2.5)), 4),
                round(float(np.percentile(boot[:, j], 97.5)), 4),
            ],
        }
    for rung in ("R4", "R5", "R6"):
        hits = sum(
            x["bearing"]
            for q in questions
            for x in done[f"{sname}:{q['id']}"]["rungs"][rung]["facts"]
        )
        out[rung + "_fact_hits"] = {
            "bearing": int(hits),
            "n_facts": sum(len(q["facts"]) for q in questions),
        }
    return out


def verdict(point, ci, floor=0.03):
    if ci[0] > 0 and point >= floor:
        return "CONFIRMED"
    if ci[1] < floor:
        return "REFUTED at the pre-registered floor"
    return "INCONCLUSIVE"


q_agg = aggregate("qasper", q_questions, q_r3)
h_agg = aggregate("hold", hold_q)
summary = {
    "addendum": "A2 (c4555fc, before any A2 result)",
    "models": {
        "R4_embedder": "BAAI/bge-small-en-v1.5",
        "R5_reranker": "BAAI/bge-reranker-base batch-1",
        "R6_hyde": "qwen3:8b think-off temp0 seed20261211 via Ollama",
    },
    "unit": "question (mean over facts), clustered by paper",
    "bootstrap": "paired paper-cluster, 10000, seed 20261211",
    "qasper": q_agg,
    "hold_descriptive": h_agg,
    "HY7_R4_vs_R3_qasper": verdict(q_agg["d_hy7"]["point"], q_agg["d_hy7"]["ci95"]),
    "HY8_R5_vs_R4_qasper": verdict(q_agg["d_hy8"]["point"], q_agg["d_hy8"]["ci95"]),
    "HY9_R6_vs_R5_qasper": verdict(q_agg["d_hy9"]["point"], q_agg["d_hy9"]["ci95"]),
    "latency_s_per_question_rerank_only": {
        k: {"mean": round(float(np.mean(v)), 4), "n": len(v)} for k, v in lat.items() if v
    },
    "index_size": {
        "qasper_chunks": len(q_chunks),
        "qasper_emb_bytes": int(q_emb.nbytes),
        "qasper_emb_dim": int(q_emb.shape[1]),
        "hold_chunks": len(h_chunks),
        "hold_emb_bytes": int(h_emb.nbytes),
    },
    "hyde_passages": len(hyde),
    "hyde_sha256": hashlib.sha256(hyde_path.read_bytes()).hexdigest(),
}
(REPO / "reports/A2-summary.json").write_text(
    json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n"
)
log("summary", json.dumps(summary, indent=1)[:3000])

# traces + ledger
ledger = REPO / "reports/ledger.jsonl"
with ledger.open("a", encoding="utf-8", newline="\n") as lf:
    for sname, questions in (("qasper", q_questions), ("hold", hold_q)):
        for rung in ("R4", "R5", "R6"):
            path = REPO / f"evaluation/results/traces_{rung}_{sname}.jsonl"
            lines = []
            for q in questions:
                rec = done[f"{sname}:{q['id']}"]
                r = rec["rungs"][rung]
                lines.append(
                    json.dumps(
                        {
                            "qid": q["id"],
                            "paper": q["paper"],
                            "rung": rung,
                            "chunk_ids": r["chunk_ids"],
                            "pool_chunk_ids": r["pool_chunk_ids"],
                            "scores": r["scores"],
                            "facts": r["facts"],
                        }
                    )
                )
            path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
            lf.write(
                json.dumps(
                    {
                        "ts": datetime.now(timezone.utc).isoformat(),
                        "milestone": "A2-QUALITY",
                        "rung": rung,
                        "set": sname,
                        "file": f"evaluation\\results\\traces_{rung}_{sname}.jsonl",
                        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    }
                )
                + "\n"
            )
log("A2 RUNNER DONE")
