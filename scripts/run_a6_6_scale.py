"""A5 corpus-scale curve (Addendum A5, 1afc6e3). Descriptive.
Blocks of N papers, seeded order; R0 dense, R3 hybrid+rerank.
Resumable per-N cache in B:\\p9\\a5_cache.json."""

import hashlib
import json
import math
import random
import re
import time
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
QDIR = Path(r"B:\p9\qasper")
import os as _os

CACHE = Path(_os.environ.get("A66_CACHE", r"B:\p9\a66_cache.json"))
SEED = 20261211
MODEL = Path(
    r"A:\HDD\Work\VS Code - Python\GitHub\Project-7-DocMind-Service\models\Xenova\ms-marco-MiniLM-L-6-v2"
)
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
    s = unicodedata.normalize("NFKC", s or "")
    s = s.replace("\u2010", "-").replace("\u2011", "-").replace("\u00ad", "")
    return re.sub(r"\s+", " ", s).strip().lower()


def tokens(s):
    return [t for t in re.findall(r"[a-z0-9]+", norm(s)) if t not in STOP]


def load_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.lens = np.array([len(d) for d in docs], dtype=float)
        self.avg = self.lens.mean() if len(docs) else 1.0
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


import onnxruntime as ort
from tokenizers import Tokenizer

tok = Tokenizer.from_file(str(MODEL / "tokenizer.json"))
tok.enable_truncation(max_length=512)
opts = ort.SessionOptions()
opts.intra_op_num_threads = 4
sess = ort.InferenceSession(
    str(MODEL / "onnx/model_quantized.onnx"), sess_options=opts, providers=["CPUExecutionProvider"]
)


def rerank1(question, texts):
    scores = []
    for text in texts:
        enc = tok.encode(question, text)
        ids = np.array([enc.ids], dtype=np.int64)
        mask = np.array([enc.attention_mask], dtype=np.int64)
        types = np.array([enc.type_ids], dtype=np.int64)
        feed = {}
        for inp in sess.get_inputs():
            feed[inp.name] = {"input_ids": ids, "attention_mask": mask, "token_type_ids": types}[
                inp.name
            ]
        scores.append(float(sess.run(None, feed)[0][0][0]))
    return scores


data = json.loads((QDIR / "qasper-test-v0.3.json").read_text(encoding="utf-8"))
papers, questions = {}, []
for pid, p in data.items():
    qs = []
    for q in p.get("qas", []):
        ev, seen = [], set()
        for ans in q.get("answers", []):
            a = ans["answer"]
            if a.get("unanswerable"):
                continue
            for s in a.get("highlighted_evidence", []) or []:
                k = norm(s)
                if k and k not in seen:
                    seen.add(k)
                    ev.append(s)
        if ev:
            qs.append(
                {
                    "id": q["question_id"],
                    "paper": pid,
                    "question": q["question"],
                    "facts_norm": [norm(f) for f in ev],
                }
            )
    if qs:
        papers[pid] = True
        questions.extend(qs)
paper_ids = sorted(papers)
order = paper_ids[:]
log("papers", len(order), "questions", len(questions))

chunks0 = load_jsonl(QDIR / "chunks_r0.jsonl")
chunks3 = load_jsonl(QDIR / "chunks_r3.jsonl")
emb0 = np.load(QDIR / "emb_r0.npy")
emb3 = np.load(QDIR / "emb_r3.npy")
qemb = np.load(QDIR / "emb_questions.npy")
for emb in (emb0, emb3):
    pass
en0 = emb0 / np.linalg.norm(emb0, axis=1, keepdims=True)
en3 = emb3 / np.linalg.norm(emb3, axis=1, keepdims=True)
qn = qemb / np.linalg.norm(qemb, axis=1, keepdims=True)
sims0 = qn @ en0.T
sims3 = qn @ en3.T
norms0 = [norm(c["text"]) for c in chunks0]
norms3 = [norm(c["text"]) for c in chunks3]
by_paper0 = defaultdict(list)
by_paper3 = defaultdict(list)
for i, c in enumerate(chunks0):
    by_paper0[c["paper"]].append(i)
for i, c in enumerate(chunks3):
    by_paper3[c["paper"]].append(i)
q_index = {q["id"]: i for i, q in enumerate(questions)}


def bearing_rows(top, norms, q):
    ranks = []
    for fn in q["facts_norm"]:
        ranks.append(next((r + 1 for r, i in enumerate(top) if fn in norms[i]), None))
    return ranks


def boot_ci(rows, key):
    by = defaultdict(list)
    for r in rows:
        by[r["paper"]].append(r[key])
    pl = sorted(by)
    rng_np = np.random.default_rng(SEED)
    vals = []
    for _ in range(10000):
        pick = rng_np.choice(len(pl), size=len(pl), replace=True)
        flat = [x for i in pick for x in by[pl[i]]]
        vals.append(float(np.mean(flat)))
    return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]


cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
results = {}
import os

SEEDS = [
    int(x) for x in os.environ.get("A66_SEEDS", "20261212,20261213,20261214,20261215").split(",")
]
for SEED_CUR in SEEDS:
    rng = random.Random(SEED_CUR)
    order = paper_ids[:]
    rng.shuffle(order)
    for N in (4, 24, 64, 207):
        if f"{SEED_CUR}_{N}" in cache:
            results[f"{SEED_CUR}_{N}"] = cache[f"{SEED_CUR}_{N}"]
            log("cache N", N)
            continue
        blocks = [order[i : i + N] for i in range(0, len(order), N)] if N < 414 else [order]
        block_of = {}
        for bi, block in enumerate(blocks):
            for pid in block:
                block_of[pid] = bi
        rows = {"R0": [], "R3": []}
        # BM25 per block for R3
        block_bm = {}
        block_idx3 = {}
        for bi, block in enumerate(blocks):
            idx = [i for pid in block for i in by_paper3[pid]]
            block_idx3[bi] = idx
            block_bm[bi] = BM25([tokens(chunks3[i]["text"]) for i in idx])
        for qi, q in enumerate(questions):
            bi = block_of[q["paper"]]
            block = blocks[bi]
            idx0 = [i for pid in block for i in by_paper0[pid]]
            top0 = [idx0[i] for i in np.argsort(-sims0[qi, idx0], kind="stable")[:10]]
            ranks0 = bearing_rows(top0, norms0, q)
            rows["R0"].append(
                {
                    "paper": q["paper"],
                    "q_bearing": float(np.mean([1 if r else 0 for r in ranks0])),
                    "hit": int(any(ranks0)),
                    "mrr": 1 / min([r for r in ranks0 if r], default=10**9) if any(ranks0) else 0.0,
                    "fact_hits": sum(1 for r in ranks0 if r),
                    "n_facts": len(ranks0),
                }
            )
            idx3 = block_idx3[bi]
            dense_local = list(np.argsort(-sims3[qi, idx3], kind="stable")[:25])
            bm_scores = block_bm[bi].scores(q["question"])
            bm_local = list(np.argsort(-bm_scores, kind="stable")[:25])
            rrf = {}
            for rank, i in enumerate(dense_local, 1):
                rrf[int(i)] = rrf.get(int(i), 0) + 1 / (60 + rank)
            for rank, i in enumerate(bm_local, 1):
                rrf[int(i)] = rrf.get(int(i), 0) + 1 / (60 + rank)
            drank = {int(i): r for r, i in enumerate(dense_local)}
            pool_local = sorted(rrf, key=lambda i: (-rrf[i], drank.get(i, 999)))[:25]
            pool = [idx3[i] for i in pool_local]
            scores = rerank1(q["question"], [chunks3[i]["text"] for i in pool])
            top3 = [pool[i] for i in np.argsort(-np.array(scores), kind="stable")[:10]]
            ranks3 = bearing_rows(top3, norms3, q)
            rows["R3"].append(
                {
                    "paper": q["paper"],
                    "q_bearing": float(np.mean([1 if r else 0 for r in ranks3])),
                    "hit": int(any(ranks3)),
                    "mrr": 1 / min([r for r in ranks3 if r], default=10**9) if any(ranks3) else 0.0,
                    "fact_hits": sum(1 for r in ranks3 if r),
                    "n_facts": len(ranks3),
                }
            )
            if qi % 200 == 0:
                log("N", N, "q", qi)
        entry = {"n_blocks": len(blocks), "block_sizes": [len(b) for b in blocks][:5]}
        for rung in ("R0", "R3"):
            rr = rows[rung]
            entry[rung] = {
                "question_unit_bearing": round(float(np.mean([r["q_bearing"] for r in rr])), 4),
                "question_unit_bearing_ci95": boot_ci(rr, "q_bearing"),
                "fact_level_bearing": round(
                    sum(r["fact_hits"] for r in rr) / sum(r["n_facts"] for r in rr), 4
                ),
                "hit_at_10": round(float(np.mean([r["hit"] for r in rr])), 4),
                "hit_at_10_ci95": boot_ci(rr, "hit"),
                "mrr": round(float(np.mean([r["mrr"] for r in rr])), 4),
                "mrr_ci95": boot_ci(rr, "mrr"),
            }
        entry["R3_minus_R0_question_unit"] = round(
            entry["R3"]["question_unit_bearing"] - entry["R0"]["question_unit_bearing"], 4
        )
        results[f"{SEED_CUR}_{N}"] = entry
        cache[f"{SEED_CUR}_{N}"] = entry
        CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8")
        log("N done", N, json.dumps(entry))

summary = {
    "milestone": "A6.6 scale robustness seeds 20261212-15 (Addendum A6)",
    "grid_N": [4, 24, 64, 207],
    "seed": SEED,
    "results": results,
    "hold_separate_point": {
        "papers": 24,
        "R0_question_unit_bearing_note": "see FACTS; different question style",
    },
    "prediction": "bearing non-increasing in N (stated, not a hypothesis)",
}
out = Path(_os.environ.get("A66_OUT", str(REPO / "reports/A6-6-summary.json")))
out.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
sha = hashlib.sha256(out.read_bytes()).hexdigest()
with Path(_os.environ.get("A66_LEDGER_FILE", str(REPO / "reports/ledger.jsonl"))).open(
    "a", encoding="utf-8", newline="\n"
) as f:
    f.write(
        json.dumps(
            {
                "ts": datetime.now(timezone.utc).isoformat(),
                "milestone": "A6-6",
                "file": "reports/A6-6-summary.json",
                "sha256": sha,
            }
        )
        + "\n"
    )
print("WRITTEN", sha, flush=True)
