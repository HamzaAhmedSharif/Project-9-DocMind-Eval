"""E3 R2 hybrid: dense top25 + BM25 top25, RRF k=60, batch-1 rerank.
HOLD + control, HY1 verdict, k={20,100} sensitivities (exploratory)."""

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


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("\u2010", "-").replace("\u2011", "-").replace("\u00ad", "")
    return re.sub(r"\s+", " ", s).strip().lower()


def load_jsonl(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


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


# toy verification (hand-checkable)
toy = BM25([["cat", "sat"], ["dog", "sat", "sat"]])
print("toy bm25 cat:", toy.scores("cat"), flush=True)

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


def embed_questions(questions):
    qt = Tokenizer.from_file(SNAP + r"\tokenizer.json")
    qt.enable_truncation(max_length=256)
    qt.enable_padding(pad_id=0, pad_token="[PAD]")
    enc = qt.encode_batch(questions)
    ids = torch.tensor([e.ids for e in enc])
    mask = torch.tensor([e.attention_mask for e in enc])
    model = AutoModel.from_pretrained(SNAP).eval()
    with torch.no_grad():
        out = model(input_ids=ids, attention_mask=mask).last_hidden_state
    m = mask.unsqueeze(-1).float()
    return ((out * m).sum(1) / m.sum(1)).numpy().astype(np.float32)


def run_set(name, chunks, emb, questions, ann, qemb):
    """questions: list of dicts id/paper/question/facts(accept list)."""
    bm = BM25([tokens(c["text"]) for c in chunks])
    emb_n = emb / np.linalg.norm(emb, axis=1, keepdims=True)
    sims = (qemb / np.linalg.norm(qemb, axis=1, keepdims=True)) @ emb_n.T
    variants = {}
    for k in (60, 20, 100):
        fact_rows, traces = [], []
        for qi, q in enumerate(questions):
            dense_pool = list(np.argsort(-sims[qi])[:25])
            bm_scores = bm.scores(q["question"])
            bm_pool = list(np.argsort(-bm_scores)[:25])
            rrf = {}
            for rank, idx in enumerate(dense_pool, 1):
                rrf[idx] = rrf.get(idx, 0) + 1 / (k + rank)
            for rank, idx in enumerate(bm_pool, 1):
                rrf[idx] = rrf.get(idx, 0) + 1 / (k + rank)
            dense_rank = {idx: r for r, idx in enumerate(dense_pool)}
            pool = sorted(rrf, key=lambda i: (-rrf[i], dense_rank.get(i, 999)))[:25]
            scores = rerank1(q["question"], [chunks[i]["text"] for i in pool])
            top = [pool[i] for i in sorted(range(len(pool)), key=lambda i: -scores[i])[:10]]
            traces.append(
                {
                    "qid": q["id"],
                    "paper_id": q["paper"],
                    "rung": "R2",
                    "set": name,
                    "rrf_k": k,
                    "chunk_ids": [chunks[i]["chunk_id"] for i in top],
                    "pool_chunk_ids": [chunks[i]["chunk_id"] for i in pool],
                }
            )
            ctx = norm(" ".join(chunks[i]["text"] for i in top))
            for fi, accept in enumerate(q["facts"]):
                sent = (ann.get(f"{q['id']}#{fi}") or {}).get("sentence", "")
                fact_rows.append(
                    {
                        "qid": q["id"],
                        "paper": q["paper"],
                        "fact": fi,
                        "presence": int(any(re.search(p, ctx, re.IGNORECASE) for p in accept if p)),
                        "bearing": int(
                            bool(sent) and any(sent in norm(chunks[i]["text"]) for i in top)
                        ),
                    }
                )
            if qi % 20 == 0:
                print(name, "k", k, "q", qi, flush=True)
        variants[k] = (fact_rows, traces)
    return variants


# HOLD
chunks = load_jsonl(REPO / "corpus/chunks_r0.jsonl")
emb = np.load(REPO / "corpus/embeddings_r0.npy")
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
qemb = embed_questions([q["question"] for q in questions])
hold = run_set("hold", chunks, emb, questions, ann, qemb)

# R1 bearing per fact from sealed summary traces recompute:
r1_traces = {t["qid"]: t for t in load_jsonl(REPO / "evaluation/results/traces_R1_hold.jsonl")}
chunk_by_id = {c["chunk_id"]: c["text"] for c in chunks}
r1_bearing = {}
for q in questions:
    top_texts = [chunk_by_id[cid] for cid in r1_traces[q["id"]]["chunk_ids"]]
    for fi in range(len(q["facts"])):
        sent = (ann.get(f"{q['id']}#{fi}") or {}).get("sentence", "")
        r1_bearing[(q["id"], fi)] = int(bool(sent) and any(sent in norm(t) for t in top_texts))

fact_rows, traces = hold[60]
for fr in fact_rows:
    fr["r1_bearing"] = r1_bearing[(fr["qid"], fr["fact"])]
    fr["delta_bearing"] = fr["bearing"] - fr["r1_bearing"]

rng = np.random.default_rng(SEED)
papers = sorted({x["paper"] for x in fact_rows})
by_paper = defaultdict(list)
for x in fact_rows:
    by_paper[x["paper"]].append(x)


def boot(fn, n=10000):
    vals = []
    for _ in range(n):
        flat = [x for p in rng.choice(papers, len(papers)) for x in by_paper[p]]
        vals.append(fn(flat))
    return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]


summary = {}
for metric in ("presence", "bearing"):
    summary[f"R2_{metric}"] = {
        "hits": int(sum(x[metric] for x in fact_rows)),
        "n": len(fact_rows),
        "point": round(float(np.mean([x[metric] for x in fact_rows])), 4),
        "ci95": boot(lambda f, m=metric: np.mean([x[m] for x in f])),
    }
delta = float(np.mean([x["delta_bearing"] for x in fact_rows]))
delta_ci = boot(lambda f: np.mean([x["delta_bearing"] for x in f]))
summary["R2_minus_R1_bearing"] = {"point": round(delta, 4), "ci95": delta_ci}
if delta_ci[0] > 0 and delta >= 0.03:
    verdict = "CONFIRMED"
elif delta_ci[1] < 0.03:
    verdict = "REFUTED at the pre-registered floor"
else:
    verdict = "INCONCLUSIVE"
summary["HY1"] = verdict
for k in (20, 100):
    fr, _ = hold[k]
    summary[f"sensitivity_k{k}"] = {
        "presence_hits": int(sum(x["presence"] for x in fr)),
        "bearing_hits": int(sum(x["bearing"] for x in fr)),
        "label": "exploratory, never selecting",
    }

# Control
c_chunks = load_jsonl(REPO / "corpus/chunks_control_r0.jsonl")
c_emb = np.load(REPO / "corpus/embeddings_control_r0.npy")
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
# control question vectors: vendored reference (first 12 rows d01-d12)
qvec = np.load(
    Path(
        r"A:\HDD\Work\VS Code - Python\GitHub"
        r"\Project-7-DocMind-Service\evaluation\fixtures"
        r"\reference_question_vectors.npy"
    )
)[:12]
control = run_set("control", c_chunks, c_emb, c_questions, c_ann, qvec)
cfr, ctraces = control[60]
summary["control_R2"] = {
    "presence_hits": int(sum(x["presence"] for x in cfr)),
    "bearing_hits": int(sum(x["bearing"] for x in cfr)),
    "n": len(cfr),
}
print(json.dumps(summary, indent=1), flush=True)

out_dir = REPO / "evaluation/results"
for name, tr in (("hold", traces), ("control", ctraces)):
    p = out_dir / f"traces_R2_{name}.jsonl"
    p.write_text("\n".join(json.dumps(t) for t in tr) + "\n", encoding="utf-8", newline="\n")
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    with (REPO / "reports/ledger.jsonl").open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(
            json.dumps(
                {
                    "ts": datetime.now(timezone.utc).isoformat(),
                    "milestone": "E3",
                    "rung": "R2",
                    "set": name,
                    "file": str(p.relative_to(REPO)),
                    "sha256": digest,
                    "summary": summary,
                }
            )
            + "\n"
        )
    print(name, "traces sha256", digest[:16], flush=True)
(REPO / "reports/E3-r2-summary.json").write_text(
    json.dumps(summary, indent=1), encoding="utf-8", newline="\n"
)
print("E3 R2 DONE", flush=True)
