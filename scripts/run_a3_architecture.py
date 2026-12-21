"""A3 architecture ladder per Addendum A3 (committed 7c0f342 before any
A3 result). Base R3 sealed config: MiniLM embedder/reranker batch-1,
hybrid BM25/RRF k=60 pools 25, aligned 150w chunks, top_k=10, global.
R7 paper routing (max dense chunk sim, top-10 papers, restricted
hybrid+rerank); R8 aligned 100w chunks on R7; R9 multi-query
(qwen3:8b, 3 rephrasings, RRF-fused pools, reranker original) on R8.
QASPER primary, HOLD descriptive. Resumable; caches B:\\p9\\qasper\\."""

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
from pypdf import PdfReader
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


def chunk_aligned(pid, text, target=150, overlap=25, hard_max=250, tag="r3"):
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
                "chunk_id": f"{pid}#{tag}-{len(chunks)}",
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


# ---------- sets ----------
data = json.loads((QDIR / "qasper-test-v0.3.json").read_text(encoding="utf-8"))
q_papers, q_questions = {}, []
for pid, p in data.items():
    parts = [p.get("title", ""), p.get("abstract", "")]
    for sec in p.get("full_text", []):
        if sec.get("section_name"):
            parts.append(sec["section_name"])
        parts.extend(sec.get("paragraphs", []))
    text = "\n".join(x for x in parts if x and x.strip())
    qs = []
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
            qs.append(
                {"id": q["question_id"], "paper": pid, "question": q["question"], "facts": ev}
            )
    if qs:
        q_papers[pid] = text
        q_questions.extend(qs)
log("qasper", len(q_papers), len(q_questions), sum(len(q["facts"]) for q in q_questions))

hold_q = []
ann = {}
for line in (
    (REPO / "evaluation/annotations/evidence_sentences.jsonl")
    .read_text(encoding="utf-8")
    .splitlines()
):
    if line.strip():
        a = json.loads(line)
        ann[a["fact_id"]] = a.get("sentence", "")
for line in (
    (REPO / "evaluation/frozen/holdout_questions.jsonl").read_text(encoding="utf-8").splitlines()
):
    if not line.strip():
        continue
    r = json.loads(line)
    if not r.get("answerable", True):
        continue
    facts = [
        {"accept": kf.get("accept", []), "sentence": ann.get(f"{r['id']}#{i}", "")}
        for i, kf in enumerate(r.get("key_facts", []))
    ]
    hold_q.append(
        {"id": r["id"], "paper": r["paper_id"], "question": r["question"], "facts": facts}
    )
log("hold", len(hold_q), sum(len(q["facts"]) for q in hold_q))

# HOLD paper texts from corpus PDFs (same extraction as S1 cut rate)

manifest = json.loads(
    (REPO / "evaluation/frozen/heldout_manifest.json").read_text(encoding="utf-8")
)
h_papers = {}
for p in manifest["papers"]:
    pdf = REPO / "corpus" / f"{p['arxiv_id']}.pdf"
    h_papers[p["arxiv_id"]] = "\n".join(
        (pg.extract_text() or "") for pg in PdfReader(str(pdf)).pages
    )
log("hold papers", len(h_papers))

# ---------- embedder ----------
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


def load_jsonl(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def get_chunks_emb(name, builder):
    cf, ef = QDIR / f"chunks_{name}.jsonl", QDIR / f"emb_{name}.npy"
    if cf.exists() and ef.exists():
        chunks, emb = load_jsonl(cf), np.load(ef)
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


def build_aligned(papers, target, tag):
    def build():
        chunks, over = [], 0
        for pid, text in papers.items():
            c, o = chunk_aligned(pid, text, target=target, tag=tag)
            chunks += c
            over += o
        return chunks, over

    return build


q_chunks3, q_emb3 = get_chunks_emb("r3", build_aligned(q_papers, 150, "r3"))
q_chunks8, q_emb8 = get_chunks_emb("r8", build_aligned(q_papers, 100, "r8"))
h_chunks3 = load_jsonl(REPO / "corpus/chunks_r3.jsonl")
h_emb3 = np.load(REPO / "corpus/embeddings_r3.npy")
h_chunks8, h_emb8 = get_chunks_emb("hold_r8", build_aligned(h_papers, 100, "r8"))
log("chunks q3/q8/h3/h8", len(q_chunks3), len(q_chunks8), len(h_chunks3), len(h_chunks8))

qf = QDIR / "emb_questions.npy"
q_qemb = (
    np.load(qf)
    if qf.exists() and len(np.load(qf)) == len(q_questions)
    else embed([q["question"] for q in q_questions], "q-questions")
)
hqf = QDIR / "emb_hold_questions_minilm.npy"
if hqf.exists() and len(np.load(hqf)) == len(hold_q):
    h_qemb = np.load(hqf)
else:
    h_qemb = embed([q["question"] for q in hold_q], "h-questions")
    np.save(hqf, h_qemb)
log("question embeddings ready")


# ---------- BM25 + reranker ----------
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


tok = Tokenizer.from_file(str(MODEL / "tokenizer.json"))
tok.enable_truncation(max_length=512)
opts = ort.SessionOptions()
opts.enable_cpu_mem_arena = False
sess = ort.InferenceSession(
    str(MODEL / "onnx/model_quantized.onnx"),
    sess_options=opts,
    providers=["CPUExecutionProvider"],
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
    def __init__(self, chunks, emb, qemb):
        self.chunks = chunks
        self.norms = [norm(c["text"]) for c in chunks]
        en = emb / np.linalg.norm(emb, axis=1, keepdims=True)
        qn = qemb / np.linalg.norm(qemb, axis=1, keepdims=True)
        self.sims = qn @ en.T
        self.bm = BM25([tokens(c["text"]) for c in chunks])
        self.paper_chunks = defaultdict(list)
        for i, c in enumerate(chunks):
            self.paper_chunks[c["paper"]].append(i)


def routed_papers(idx, qi, top_papers=10):
    best = {}
    row = idx.sims[qi]
    for pid, idxs in idx.paper_chunks.items():
        best[pid] = float(row[idxs].max())
    return [p for p, _ in sorted(best.items(), key=lambda kv: -kv[1])[:top_papers]]


def hybrid_pool_routed(idx, sims_row, bm_query, allowed):
    allow = np.zeros(len(idx.chunks), dtype=bool)
    allow[allowed] = True
    dense_scores = np.where(allow, sims_row, -np.inf)
    bm_scores = np.where(allow, idx.bm.scores(bm_query), -np.inf)
    dense_pool = list(np.argsort(-dense_scores, kind="stable")[:25])
    bm_pool = list(np.argsort(-bm_scores, kind="stable")[:25])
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


# ---------- multi-query generation (local only) ----------
mq_path = QDIR / "multiquery.jsonl"
mq = {}
if mq_path.exists():
    for line in mq_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            mq[r["qid"]] = r["variants"]
log("multiquery cached", len(mq))


def gen_variants(question):
    prompt = (
        "Rephrase the following scientific question in 3 different ways, "
        "keeping the same meaning. Output exactly 3 lines, one rephrasing "
        f"per line, no numbering.\n\nQuestion: {question}\n\nRephrasings:"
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
        text = json.loads(resp.read())["response"].strip()
    lines = [re.sub(r"^\s*\d+[.)]\s*", "", x).strip() for x in text.splitlines() if x.strip()]
    variants = [x for x in lines if len(x) > 5][:3]
    while len(variants) < 3:
        variants.append(question)
    return variants


all_q = [("qasper", q) for q in q_questions] + [("hold", q) for q in hold_q]
gen_t0 = time.time()
with mq_path.open("a", encoding="utf-8", newline="\n") as fh:
    for n, (sname, q) in enumerate(all_q):
        key = f"{sname}:{q['id']}"
        if key in mq:
            continue
        variants = gen_variants(q["question"])
        mq[key] = variants
        fh.write(json.dumps({"qid": key, "variants": variants}) + "\n")
        fh.flush()
        if n % 50 == 0:
            log("multiquery gen", n, "/", len(all_q))
gen_secs = time.time() - gen_t0
log("multiquery done", len(mq), "gen_secs_this_run", round(gen_secs, 1))


# variant embeddings
def variant_emb(sname, questions):
    cache = QDIR / f"emb_{sname}_variants.npy"
    texts = [v for q in questions for v in mq[f"{sname}:{q['id']}"]]
    if cache.exists() and len(np.load(cache)) == len(texts):
        return np.load(cache)
    emb = embed(texts, f"{sname}-variants")
    np.save(cache, emb)
    return emb


q_var_emb = variant_emb("qasper", q_questions)
h_var_emb = variant_emb("hold", hold_q)

q_idx3, q_idx8 = Index(q_chunks3, q_emb3, q_qemb), Index(q_chunks8, q_emb8, q_qemb)
h_idx3, h_idx8 = Index(h_chunks3, h_emb3, h_qemb), Index(h_chunks8, h_emb8, h_qemb)
log("indexes ready")

# ---------- run rungs, resumable ----------
prog_path = QDIR / "progress_a3.jsonl"
done = {}
if prog_path.exists():
    for line in prog_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            done[r["key"]] = r
log("a3 progress done", len(done))
lat = defaultdict(list)


def run_set(sname, questions, idx3, idx8, var_emb, scorer):
    en8 = q_emb8 if sname == "qasper" else h_emb8
    en8n = en8 / np.linalg.norm(en8, axis=1, keepdims=True)
    with prog_path.open("a", encoding="utf-8", newline="\n") as pf:
        for qi, q in enumerate(questions):
            key = f"{sname}:{q['id']}"
            if key in done:
                continue
            rec = {"key": key, "qid": q["id"], "paper": q["paper"], "set": sname, "rungs": {}}
            # R7: routing on R3 chunks, restricted hybrid+rerank
            t = time.time()
            papers7 = routed_papers(idx3, qi)
            allowed7 = [i for p in papers7 for i in idx3.paper_chunks[p]]
            pool7 = hybrid_pool_routed(idx3, idx3.sims[qi], q["question"], allowed7)
            s7 = rerank1(q["question"], [idx3.chunks[i]["text"] for i in pool7])
            top7 = [pool7[i] for i in sorted(range(len(pool7)), key=lambda i: -s7[i])[:10]]
            lat[f"{sname}_R7"].append(time.time() - t)
            rec["routed_papers_r7"] = papers7
            rec["routing_hit_r7"] = int(q["paper"] in papers7)
            rec["rungs"]["R7"] = {
                "chunk_ids": [idx3.chunks[i]["chunk_id"] for i in top7],
                "pool_chunk_ids": [idx3.chunks[i]["chunk_id"] for i in pool7],
                "scores": [round(float(s7[pool7.index(i)]), 6) for i in top7],
                "facts": scorer(idx3, pool7, top7, q),
            }
            # R8: routing on R8 chunks (100w), restricted hybrid+rerank
            t = time.time()
            papers8 = routed_papers(idx8, qi)
            allowed8 = [i for p in papers8 for i in idx8.paper_chunks[p]]
            pool8 = hybrid_pool_routed(idx8, idx8.sims[qi], q["question"], allowed8)
            s8 = rerank1(q["question"], [idx8.chunks[i]["text"] for i in pool8])
            top8 = [pool8[i] for i in sorted(range(len(pool8)), key=lambda i: -s8[i])[:10]]
            lat[f"{sname}_R8"].append(time.time() - t)
            rec["routed_papers_r8"] = papers8
            rec["routing_hit_r8"] = int(q["paper"] in papers8)
            rec["rungs"]["R8"] = {
                "chunk_ids": [idx8.chunks[i]["chunk_id"] for i in top8],
                "pool_chunk_ids": [idx8.chunks[i]["chunk_id"] for i in pool8],
                "scores": [round(float(s8[pool8.index(i)]), 6) for i in top8],
                "facts": scorer(idx8, pool8, top8, q),
            }
            # R9: multi-query pools per variant, RRF-fused, on R8 routing
            t = time.time()
            variants = mq[key]
            fused = {}
            for vi, variant in enumerate(variants):
                vemb = var_emb[qi * 3 + vi]
                vsims = (vemb / np.linalg.norm(vemb)) @ en8n.T
                pool_v = hybrid_pool_routed(idx8, vsims, variant, allowed8)
                for rank, i in enumerate(pool_v, 1):
                    fused[i] = fused.get(i, 0) + 1 / (60 + rank)
            pool9 = sorted(fused, key=lambda i: -fused[i])[:25]
            s9 = rerank1(q["question"], [idx8.chunks[i]["text"] for i in pool9])
            top9 = [pool9[i] for i in sorted(range(len(pool9)), key=lambda i: -s9[i])[:10]]
            lat[f"{sname}_R9"].append(time.time() - t)
            rec["rungs"]["R9"] = {
                "chunk_ids": [idx8.chunks[i]["chunk_id"] for i in top9],
                "pool_chunk_ids": [idx8.chunks[i]["chunk_id"] for i in pool9],
                "scores": [round(float(s9[pool9.index(i)]), 6) for i in top9],
                "facts": scorer(idx8, pool9, top9, q),
            }
            pf.write(json.dumps(rec) + "\n")
            pf.flush()
            done[key] = rec
            if qi % 50 == 0:
                log(sname, "q", qi, "/", len(questions))


run_set(
    "qasper",
    q_questions,
    q_idx3,
    q_idx8,
    q_var_emb,
    lambda idx, pool, top, q: score_qasper(idx, pool, top, [norm(f) for f in q["facts"]]),
)
run_set(
    "hold",
    hold_q,
    h_idx3,
    h_idx8,
    h_var_emb,
    lambda idx, pool, top, q: score_hold(idx, pool, top, q["facts"]),
)
log("retrieval done", len(done))


# ---------- aggregate ----------
def sealed_bearing(path, questions):
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            rows[r["qid"]] = float(np.mean([x["bearing"] for x in r["facts"]]))
    return [rows[q["id"]] for q in questions]


def aggregate(sname, questions, r3_vals):
    qrows = []
    for qi, q in enumerate(questions):
        rec = done[f"{sname}:{q['id']}"]
        row = {"paper": q["paper"], "R3_bearing": r3_vals[qi]}
        for rung in ("R7", "R8", "R9"):
            fr = rec["rungs"][rung]["facts"]
            row[f"{rung}_bearing"] = float(np.mean([x["bearing"] for x in fr]))
            row[f"{rung}_presence"] = float(np.mean([x["presence"] for x in fr]))
        row["d_hy10"] = row["R7_bearing"] - row["R3_bearing"]
        row["d_hy11"] = row["R8_bearing"] - row["R7_bearing"]
        row["d_hy12"] = row["R9_bearing"] - row["R8_bearing"]
        row["routing_r7"] = rec["routing_hit_r7"]
        row["routing_r8"] = rec["routing_hit_r8"]
        qrows.append(row)
    papers_list = sorted({r["paper"] for r in qrows})
    pidx = {p: i for i, p in enumerate(papers_list)}
    metrics = [k for k in qrows[0] if k != "paper"]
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
    for rung in ("R7", "R8", "R9"):
        hits = sum(
            x["bearing"]
            for q in questions
            for x in done[f"{sname}:{q['id']}"]["rungs"][rung]["facts"]
        )
        n = sum(len(q["facts"]) for q in questions)
        out[rung + "_fact_hits"] = {"bearing": int(hits), "n_facts": int(n)}
    return out


def verdict(point, ci, floor=0.03):
    if ci[0] > 0 and point >= floor:
        return "CONFIRMED"
    if ci[1] < floor:
        return "REFUTED at the pre-registered floor"
    return "INCONCLUSIVE"


q_r3 = sealed_bearing(REPO / "evaluation/results/traces_R3_qasper.jsonl", q_questions)
# HOLD sealed R3 traces carry chunk_ids only; recompute bearing from
# sealed chunk_ids against R3 chunk texts + annotated sentences.
_h_norm = {c["chunk_id"]: norm(c["text"]) for c in h_chunks3}
_h_rows = {}
for _line in (
    (REPO / "evaluation/results/traces_R3_hold.jsonl").read_text(encoding="utf-8").splitlines()
):
    if _line.strip():
        _r = json.loads(_line)
        _h_rows[_r["qid"]] = _r["chunk_ids"]
h_r3 = []
for _q in hold_q:
    _ctx = [_h_norm[c] for c in _h_rows[_q["id"]]]
    h_r3.append(
        float(
            np.mean(
                [
                    int(any(norm(f["sentence"]) in c for c in _ctx)) if f["sentence"] else 0
                    for f in _q["facts"]
                ]
            )
        )
    )
q_agg = aggregate("qasper", q_questions, q_r3)
h_agg = aggregate("hold", hold_q, h_r3)
mq_hash = hashlib.sha256(mq_path.read_bytes()).hexdigest()
summary = {
    "addendum": "A3 (7c0f342, before any A3 result)",
    "base": "R3 sealed config; R7 routing, R8 100w aligned, R9 multi-query",
    "counts": {
        "qasper_papers": len(q_papers),
        "qasper_questions": len(q_questions),
        "qasper_facts": sum(len(q["facts"]) for q in q_questions),
        "hold_questions": len(hold_q),
        "hold_facts": sum(len(q["facts"]) for q in hold_q),
    },
    "chunks": {
        "qasper_r3": len(q_chunks3),
        "qasper_r8_100w": len(q_chunks8),
        "hold_r3": len(h_chunks3),
        "hold_r8_100w": len(h_chunks8),
    },
    "unit": "question (mean over facts), clustered by paper",
    "bootstrap": "paired paper-cluster, 10000, seed 20261211",
    "qasper": q_agg,
    "hold_descriptive": h_agg,
    "HY10_R7_vs_R3": verdict(q_agg["d_hy10"]["point"], q_agg["d_hy10"]["ci95"]),
    "HY11_R8_vs_R7": verdict(q_agg["d_hy11"]["point"], q_agg["d_hy11"]["ci95"]),
    "HY12_R9_vs_R8": verdict(q_agg["d_hy12"]["point"], q_agg["d_hy12"]["ci95"]),
    "routing_recall_qasper_r7": q_agg["routing_r7"],
    "routing_recall_qasper_r8": q_agg["routing_r8"],
    "latency_s_per_question_mean": {
        k: round(float(np.mean(v)), 4) for k, v in sorted(lat.items()) if v
    },
    "multiquery": {
        "model": "qwen3:8b think-off temp0 seed20261211",
        "variants_per_question": 3,
        "n_questions": len(all_q),
        "texts_local_only": True,
        "file_sha256": mq_hash,
        "gen_secs_this_run": round(gen_secs, 1),
    },
}
log("summary", json.dumps(summary)[:2500])

# ---------- seal traces ----------
out_dir = REPO / "evaluation/results"
for sname, questions in (("qasper", q_questions), ("hold", hold_q)):
    for rung in ("R7", "R8", "R9"):
        p = out_dir / f"traces_{rung}_{sname}.jsonl"
        lines = []
        for q in questions:
            rec = done[f"{sname}:{q['id']}"]
            r = rec["rungs"][rung]
            lines.append(
                json.dumps(
                    {
                        "qid": q["id"],
                        "paper_id": q["paper"],
                        "rung": rung,
                        "set": "qasper-test-v0.3" if sname == "qasper" else "hold",
                        "chunk_ids": r["chunk_ids"],
                        "pool_chunk_ids": r["pool_chunk_ids"],
                        "scores": r["scores"],
                        "facts": r["facts"],
                        "routed_papers": rec[
                            "routed_papers_r7" if rung == "R7" else "routed_papers_r8"
                        ],
                        "routing_hit": rec["routing_hit_r7" if rung == "R7" else "routing_hit_r8"],
                    }
                )
            )
        p.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        summary.setdefault("trace_sha256", {})[f"{rung}_{sname}"] = digest
        with (REPO / "reports/ledger.jsonl").open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(
                json.dumps(
                    {
                        "ts": datetime.now(timezone.utc).isoformat(),
                        "milestone": "A3-ARCHITECTURE",
                        "rung": rung,
                        "set": sname,
                        "file": str(p.relative_to(REPO)),
                        "sha256": digest,
                    }
                )
                + "\n"
            )
        log(rung, sname, "traces sha256", digest[:16])
(REPO / "reports/A3-summary.json").write_text(
    json.dumps(summary, indent=1), encoding="utf-8", newline="\n"
)
log("A3 DONE")
print(json.dumps(summary, indent=1), flush=True)
