"""E4 R3: sentence-aligned chunks + R2 pipeline. HY3, token cost,
100/200-word sensitivities (exploratory), E6 trigger statistic."""

import hashlib
import importlib.util
import json
import math
import re
import unicodedata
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


def load_jsonl(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def pages_of(pdf):
    return [(pg.extract_text() or "") for pg in PdfReader(str(pdf)).pages]


def chunk_aligned(paper_id, pages, target=150, overlap=25, hard_max=250):
    sents = []  # (text, page, words)
    for pno, page in enumerate(pages, 1):
        for s in split_sentences(page):
            sents.append((s, pno, len(s.split())))
    chunks, oversize = [], []
    i = 0
    while i < len(sents):
        j, words = i, 0
        while j < len(sents):
            w = sents[j][2]
            if words and words + w > hard_max:
                break
            words += w
            j += 1
            if words >= target:
                break
        if j == i:
            j = i + 1
            words = sents[i][2]
        if words > hard_max:
            oversize.append({"paper": paper_id, "words": words})
        chunks.append(
            {
                "chunk_id": f"{paper_id}#r3-{len(chunks)}",
                "paper": paper_id,
                "page": sents[i][1],
                "text": " ".join(s[0] for s in sents[i:j]),
            }
        )
        if j >= len(sents):
            break
        # overlap: back up whole sentences covering >= overlap words
        k, ow = j, 0
        while k > i + 1 and ow < overlap:
            k -= 1
            ow += sents[k][2]
        i = k if k > i else i + 1
    return chunks, oversize


def tokens(s):
    return [t for t in re.findall(r"[a-z0-9]+", norm(s)) if t not in STOP]


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.tfs = [Counter(d) for d in docs]
        self.lens = np.array([len(d) for d in docs], dtype=float)
        self.avg = self.lens.mean()
        df = Counter()
        for tf in self.tfs:
            df.update(tf.keys())
        n = len(docs)
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def scores(self, query):
        out = np.zeros(len(self.tfs))
        for t in set(tokens(query)):
            if t not in self.idf:
                continue
            for i, tf in enumerate(self.tfs):
                f = tf.get(t, 0)
                if f:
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
qtok = Tokenizer.from_file(SNAP + r"\tokenizer.json")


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


_model = None


def embed(texts):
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
    return np.vstack(vecs).astype(np.float32)


def run_pipeline(chunks, emb, questions, ann, qemb):
    bm = BM25([tokens(c["text"]) for c in chunks])
    emb_n = emb / np.linalg.norm(emb, axis=1, keepdims=True)
    sims = (qemb / np.linalg.norm(qemb, axis=1, keepdims=True)) @ emb_n.T
    fact_rows, traces = [], []
    for qi, q in enumerate(questions):
        dense_pool = list(np.argsort(-sims[qi])[:25])
        bm_pool = list(np.argsort(-bm.scores(q["question"]))[:25])
        rrf = {}
        for rank, idx in enumerate(dense_pool, 1):
            rrf[idx] = rrf.get(idx, 0) + 1 / (60 + rank)
        for rank, idx in enumerate(bm_pool, 1):
            rrf[idx] = rrf.get(idx, 0) + 1 / (60 + rank)
        dense_rank = {idx: r for r, idx in enumerate(dense_pool)}
        pool = sorted(rrf, key=lambda i: (-rrf[i], dense_rank.get(i, 999)))[:25]
        scores = rerank1(q["question"], [chunks[i]["text"] for i in pool])
        top = [pool[i] for i in sorted(range(len(pool)), key=lambda i: -scores[i])[:10]]
        ctx_texts = [chunks[i]["text"] for i in top]
        traces.append(
            {
                "qid": q["id"],
                "paper_id": q["paper"],
                "rung": "R3",
                "chunk_ids": [chunks[i]["chunk_id"] for i in top],
                "pool_chunk_ids": [chunks[i]["chunk_id"] for i in pool],
                "ctx_tokens": int(sum(len(qtok.encode(x).ids) for x in ctx_texts)),
            }
        )
        ctx = norm(" ".join(ctx_texts))
        for fi, accept in enumerate(q["facts"]):
            sent = (ann.get(f"{q['id']}#{fi}") or {}).get("sentence", "")
            fact_rows.append(
                {
                    "qid": q["id"],
                    "paper": q["paper"],
                    "fact": fi,
                    "presence": int(any(re.search(p, ctx, re.IGNORECASE) for p in accept if p)),
                    "bearing": int(bool(sent) and any(sent in norm(x) for x in ctx_texts)),
                }
            )
        if qi % 20 == 0:
            print("q", qi, flush=True)
    return fact_rows, traces


manifest = json.loads(
    (REPO / "evaluation/frozen/heldout_manifest.json").read_text(encoding="utf-8")
)
paper_pages = {
    p["arxiv_id"]: pages_of(REPO / "corpus" / f"{p['arxiv_id']}.pdf") for p in manifest["papers"]
}
attn = Path(
    r"A:\HDD\Work\VS Code - Python\GitHub"
    r"\Project-7-DocMind-Service\data\cache\attention.pdf"
)
rows = [
    r for r in load_jsonl(REPO / "evaluation/frozen/holdout_questions.jsonl") if r.get("answerable")
]
ann = {
    a["fact_id"]: a for a in load_jsonl(REPO / "evaluation/annotations/evidence_sentences.jsonl")
}
questions = [
    {
        "id": r["id"],
        "paper": r["paper_id"],
        "question": r["question"],
        "facts": [f["accept"] for f in r["key_facts"]],
    }
    for r in rows
]
qemb = embed([q["question"] for q in questions])

summary = {}
for target in (150, 100, 200):
    chunks, oversize = [], []
    for pid, pages in paper_pages.items():
        c, o = chunk_aligned(pid, pages, target=target)
        chunks += c
        oversize += o
    emb = embed([c["text"] for c in chunks])
    print(f"target {target}: chunks {len(chunks)} oversize {len(oversize)}", flush=True)
    fact_rows, traces = run_pipeline(chunks, emb, questions, ann, qemb)
    if target == 150:
        main_chunks, main_facts, main_traces = chunks, fact_rows, traces
        summary["chunking"] = {
            "chunks": len(chunks),
            "oversize_sentences": len(oversize),
            "words_mean": round(float(np.mean([len(c["text"].split()) for c in chunks])), 1),
            "words_p95": int(np.percentile([len(c["text"].split()) for c in chunks], 95)),
        }
        (REPO / "corpus/chunks_r3.jsonl").write_text(
            "\n".join(json.dumps(c, ensure_ascii=False) for c in chunks) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        np.save(REPO / "corpus/embeddings_r3.npy", emb)
    else:
        summary[f"sensitivity_{target}w"] = {
            "presence_hits": int(sum(x["presence"] for x in fact_rows)),
            "bearing_hits": int(sum(x["bearing"] for x in fact_rows)),
            "label": "exploratory, never selecting",
        }

# R2 fact rows recomputed from sealed traces
r2_traces = {t["qid"]: t for t in load_jsonl(REPO / "evaluation/results/traces_R2_hold.jsonl")}
r0_by_id = {c["chunk_id"]: c["text"] for c in load_jsonl(REPO / "corpus/chunks_r0.jsonl")}
r2_rows = {}
for q in questions:
    texts = [r0_by_id[cid] for cid in r2_traces[q["id"]]["chunk_ids"]]
    ctx = norm(" ".join(texts))
    for fi, accept in enumerate(q["facts"]):
        sent = (ann.get(f"{q['id']}#{fi}") or {}).get("sentence", "")
        r2_rows[(q["id"], fi)] = {
            "presence": int(any(re.search(p, ctx, re.IGNORECASE) for p in accept if p)),
            "bearing": int(bool(sent) and any(sent in norm(x) for x in texts)),
        }
for fr in main_facts:
    r2 = r2_rows[(fr["qid"], fr["fact"])]
    fr["d_bearing"] = fr["bearing"] - r2["bearing"]
    fr["d_presence"] = fr["presence"] - r2["presence"]

rng = np.random.default_rng(SEED)
papers = sorted({x["paper"] for x in main_facts})
by_paper = defaultdict(list)
for x in main_facts:
    by_paper[x["paper"]].append(x)


def boot(fn, n=10000):
    vals = []
    for _ in range(n):
        flat = [x for p in rng.choice(papers, len(papers)) for x in by_paper[p]]
        vals.append(fn(flat))
    return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]


for metric in ("presence", "bearing"):
    summary[f"R3_{metric}"] = {
        "hits": int(sum(x[metric] for x in main_facts)),
        "n": len(main_facts),
        "point": round(float(np.mean([x[metric] for x in main_facts])), 4),
        "ci95": boot(lambda f, m=metric: np.mean([x[m] for x in f])),
    }
for name, key in (("bearing", "d_bearing"), ("presence", "d_presence")):
    summary[f"R3_minus_R2_{name}"] = {
        "point": round(float(np.mean([x[key] for x in main_facts])), 4),
        "ci95": boot(lambda f, k=key: np.mean([x[k] for x in f])),
    }
db = summary["R3_minus_R2_bearing"]
dp = summary["R3_minus_R2_presence"]
if db["ci95"][0] > 0 and db["point"] >= 0.03:
    verdict = "CONFIRMED" if dp["ci95"][0] > -0.03 else "CONFIRMED WITH PRESENCE COST"
elif db["ci95"][1] < 0.03:
    verdict = "REFUTED at the pre-registered floor"
else:
    verdict = "INCONCLUSIVE"
summary["HY3"] = verdict

# token cost R2 vs R3
r2_tokens = [
    sum(len(qtok.encode(r0_by_id[cid]).ids) for cid in t["chunk_ids"]) for t in r2_traces.values()
]
r3_tokens = [t["ctx_tokens"] for t in main_traces]
summary["ctx_tokens"] = {
    "R2_mean": round(float(np.mean(r2_tokens)), 1),
    "R2_p95": int(np.percentile(r2_tokens, 95)),
    "R3_mean": round(float(np.mean(r3_tokens)), 1),
    "R3_p95": int(np.percentile(r3_tokens, 95)),
}

# control R3
c_chunks, _ = chunk_aligned("1706.03762", pages_of(attn))
c_emb = embed([c["text"] for c in c_chunks])
spec = importlib.util.spec_from_file_location("p7q", REPO / "evaluation/frozen/p7_questions.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
c_questions = [
    {
        "id": q["id"],
        "paper": "1706.03762",
        "question": q["question"],
        "facts": [[f["answer_regex"]] for f in q.get("key_facts", [])],
    }
    for q in mod.QUESTIONS
    if q.get("type") == "doc"
]
c_ann = {
    a["fact_id"]: a
    for a in load_jsonl(REPO / "evaluation/annotations/control_evidence_sentences.jsonl")
}
qvec = np.load(
    Path(
        r"A:\HDD\Work\VS Code - Python\GitHub"
        r"\Project-7-DocMind-Service\evaluation\fixtures"
        r"\reference_question_vectors.npy"
    )
)[:12]
cfr, ctraces = run_pipeline(c_chunks, c_emb, c_questions, c_ann, qvec)
summary["control_R3"] = {
    "presence_hits": int(sum(x["presence"] for x in cfr)),
    "bearing_hits": int(sum(x["bearing"] for x in cfr)),
    "n": len(cfr),
}

# E6 trigger: non-bearing at R3, low overlap share
qtext = {q["id"]: q["question"] for q in questions}
non_bearing = [x for x in main_facts if not x["bearing"]]
low = []
for x in non_bearing:
    sent = (ann.get(f"{x['qid']}#{x['fact']}") or {}).get("sentence", "")
    a, b = set(tokens(qtext[x["qid"]])), set(tokens(sent))
    jac = len(a & b) / len(a | b) if a | b else 0.0
    if jac < 0.15:
        low.append(x)
share = len(low) / len(non_bearing) if non_bearing else 0.0
n_q = len({x["qid"] for x in low})
summary["E6_trigger"] = {
    "non_bearing_facts": len(non_bearing),
    "low_overlap_facts": len(low),
    "share": round(share, 4),
    "questions": n_q,
    "triggered": bool(share >= 0.30 and n_q >= 8),
}
print(json.dumps(summary, indent=1), flush=True)

for name, tr in (("hold", main_traces), ("control", ctraces)):
    p = REPO / f"evaluation/results/traces_R3_{name}.jsonl"
    p.write_text("\n".join(json.dumps(t) for t in tr) + "\n", encoding="utf-8", newline="\n")
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    with (REPO / "reports/ledger.jsonl").open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(
            json.dumps(
                {
                    "ts": datetime.now(timezone.utc).isoformat(),
                    "milestone": "E4",
                    "rung": "R3",
                    "set": name,
                    "file": str(p.relative_to(REPO)),
                    "sha256": digest,
                    "summary": summary,
                }
            )
            + "\n"
        )
    print(name, "traces sha256", digest[:16], flush=True)
(REPO / "reports/E4-r3-summary.json").write_text(
    json.dumps(summary, indent=1), encoding="utf-8", newline="\n"
)
print("E4 R3 DONE", flush=True)
