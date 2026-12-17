"""E2 HOLD baselines: R0/R1 presence+bearing, cluster CIs,
batching agreement, traces + ledger. ORT reranker batch-1."""

import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
MODEL = Path(
    r"A:\HDD\Work\VS Code - Python\GitHub\Project-7-DocMind-Service"
    r"\models\Xenova\ms-marco-MiniLM-L-6-v2"
)
SEED = 20261211


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("\u2010", "-").replace("\u2011", "-").replace("\u00ad", "")
    return re.sub(r"\s+", " ", s).strip().lower()


def load_jsonl(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


chunks = load_jsonl(REPO / "corpus/chunks_r0.jsonl")
emb = np.load(REPO / "corpus/embeddings_r0.npy")
rows = [
    r for r in load_jsonl(REPO / "evaluation/frozen/holdout_questions.jsonl") if r.get("answerable")
]
ann = {
    a["fact_id"]: a for a in load_jsonl(REPO / "evaluation/annotations/evidence_sentences.jsonl")
}
print("chunks", flush=True) if False else print(
    "chunks", len(chunks), "questions", len(rows), "facts", sum(len(r["key_facts"]) for r in rows)
)

emb_n = emb / np.linalg.norm(emb, axis=1, keepdims=True)
# Question embeddings via transformers (fastembed cache was cleaned;
# verified cosine 1.000000 vs stored fastembed chunk vectors, 8 chunks).
import torch
from transformers import AutoModel

SNAP = (
    r"C:\Users\ha684\.cache\huggingface\hub"
    r"\models--sentence-transformers--all-MiniLM-L6-v2\snapshots"
    r"\1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
)
_qtok = Tokenizer.from_file(SNAP + r"\tokenizer.json")
_qtok.enable_truncation(max_length=256)
_qtok.enable_padding(pad_id=0, pad_token="[PAD]")
_enc = _qtok.encode_batch([r["question"] for r in rows])
_ids = torch.tensor([e.ids for e in _enc])
_mask = torch.tensor([e.attention_mask for e in _enc])
_model = AutoModel.from_pretrained(SNAP).eval()
with torch.no_grad():
    _out = _model(input_ids=_ids, attention_mask=_mask).last_hidden_state
_m = _mask.unsqueeze(-1).float()
qemb = ((_out * _m).sum(1) / _m.sum(1)).numpy().astype(np.float32)
sims = (qemb / np.linalg.norm(qemb, axis=1, keepdims=True)) @ emb_n.T

tok = Tokenizer.from_file(str(MODEL / "tokenizer.json"))
tok.enable_truncation(max_length=512)
tok.enable_padding(pad_id=0, pad_token="[PAD]")
opts = ort.SessionOptions()
opts.enable_cpu_mem_arena = False
sess = ort.InferenceSession(
    str(MODEL / "onnx/model_quantized.onnx"), sess_options=opts, providers=["CPUExecutionProvider"]
)
inputs = [e.name for e in sess.get_inputs()]


def rerank(question, texts, batch):
    if batch == 1:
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
        return np.array(scores)
    enc = tok.encode_batch([(question, t) for t in texts])
    arrays = {
        "input_ids": np.array([e.ids for e in enc], dtype=np.int64),
        "attention_mask": np.array([e.attention_mask for e in enc], dtype=np.int64),
        "token_type_ids": np.array([e.type_ids for e in enc], dtype=np.int64),
    }
    feed = {n: arrays[n] for n in inputs if n in arrays}
    parts = []
    for s in range(0, len(texts), batch):
        sub = {n: a[s : s + batch] for n, a in feed.items()}
        logits = np.asarray(sess.run(None, sub)[0], dtype=np.float64)
        parts.append(logits[:, 0] if logits.ndim == 2 else logits)
    return np.concatenate(parts)


print("stage: rerank start", flush=True)
results = {}
agree = 0
for qi, r in enumerate(rows):
    print("q", qi, flush=True)
    pool = list(np.argsort(-sims[qi])[:25])
    texts = [chunks[i]["text"] for i in pool]
    s1 = rerank(r["question"], texts, 1)
    s5 = rerank(r["question"], texts, 5)
    top1 = [pool[i] for i in sorted(range(25), key=lambda i: -s1[i])[:10]]
    top5 = [pool[i] for i in sorted(range(25), key=lambda i: -s5[i])[:10]]
    agree += len(set(top1) & set(top5)) / 10
    results[r["id"]] = {
        "paper": r["paper_id"],
        "R0": pool[:10],
        "R1": top1,
        "dense_scores": [float(sims[qi][i]) for i in pool],
        "rerank_scores": [float(x) for x in s1],
        "pool": pool,
    }
print("batching top10 agreement batch1-vs-5:", round(agree / len(rows), 4))

print("stage: scoring start", flush=True)
fact_rows = []
for r in rows:
    for fi, f in enumerate(r["key_facts"]):
        sent = (ann.get(f"{r['id']}#{fi}") or {}).get("sentence", "")
        rec = {"qid": r["id"], "paper": r["paper_id"], "fact": fi}
        for rung in ("R0", "R1"):
            top = results[r["id"]][rung]
            ctx = norm(" ".join(chunks[i]["text"] for i in top))
            rec[rung + "_presence"] = int(
                any(re.search(p, ctx, re.IGNORECASE) for p in f["accept"] if p)
            )
            rec[rung + "_bearing"] = int(
                bool(sent) and any(sent in norm(chunks[i]["text"]) for i in top)
            )
        fact_rows.append(rec)

print("stage: bootstrap start", flush=True)
rng = np.random.default_rng(SEED)
papers = sorted({x["paper"] for x in fact_rows})
by_paper = defaultdict(list)
for x in fact_rows:
    by_paper[x["paper"]].append(x)


def boot(fn, n=10000):
    vals = []
    for _ in range(n):
        sample = [by_paper[p] for p in rng.choice(papers, len(papers))]
        flat = [x for grp in sample for x in grp]
        vals.append(fn(flat))
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


print("stage: summary start", flush=True)
summary = {}
for rung in ("R0", "R1"):
    for metric in ("presence", "bearing"):
        key = f"{rung}_{metric}"
        point = np.mean([x[key] for x in fact_rows])
        lo, hi = boot(lambda flat, k=key: np.mean([x[k] for x in flat]))
        summary[key] = {
            "point": round(float(point), 4),
            "ci95": [round(lo, 4), round(hi, 4)],
            "hits": int(sum(x[key] for x in fact_rows)),
            "n": len(fact_rows),
        }
    gap = summary[f"{rung}_presence"]["point"] - summary[f"{rung}_bearing"]["point"]
    summary[f"{rung}_gap_ret"] = round(gap, 4)
disc = np.mean([x["R0_bearing"] != x["R1_bearing"] for x in fact_rows])
summary["bearing_discordance_R0_R1"] = round(float(disc), 4)
summary["batching_agreement"] = round(agree / len(rows), 4)
print(json.dumps(summary, indent=1))

out_dir = REPO / "evaluation/results"
out_dir.mkdir(parents=True, exist_ok=True)
for rung in ("R0", "R1"):
    lines = []
    for r in rows:
        res = results[r["id"]]
        lines.append(
            json.dumps(
                {
                    "qid": r["id"],
                    "paper_id": r["paper_id"],
                    "rung": rung,
                    "set": "hold",
                    "chunk_ids": [chunks[i]["chunk_id"] for i in res[rung]],
                    "pool_chunk_ids": [chunks[i]["chunk_id"] for i in res["pool"]],
                    "dense_scores": res["dense_scores"],
                    "rerank_scores": res["rerank_scores"] if rung == "R1" else None,
                }
            )
        )
    p = out_dir / f"traces_{rung}_hold.jsonl"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    ledger = REPO / "reports/ledger.jsonl"
    with ledger.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(
            json.dumps(
                {
                    "ts": datetime.now(timezone.utc).isoformat(),
                    "milestone": "E2",
                    "rung": rung,
                    "set": "hold",
                    "file": str(p.relative_to(REPO)),
                    "sha256": digest,
                    "summary": summary,
                }
            )
            + "\n"
        )
    print(rung, "traces sha256", digest[:16])
(REPO / "reports/E2-hold-summary.json").write_text(
    json.dumps(summary, indent=1), encoding="utf-8", newline="\n"
)
print("E2 HOLD DONE")
