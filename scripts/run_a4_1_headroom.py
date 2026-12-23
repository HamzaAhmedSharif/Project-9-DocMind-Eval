"""A4.1 headroom diagnostics per Addendum A4 v2 (7b231b3).
Recompute + no-rerank deep retrieval only. No generation, no R10 run.
Fact-level pool metrics (S3 definition); hit@10/MRR question-level.
Oracle@10: greedy cover over all chunks bearing >=1 fact (lower bound).
Pools: R0/R1 dense depth100; R2/R3 dense+BM25 depth100 RRF k=60 fused,
top 25/50/100 of fused list, no reranking. Reranker loss@25 = pool25
bearing - top10 bearing (fact-level, S3)."""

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

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
QDIR = Path(r"B:\p9\qasper")
SNAP = (
    r"C:\Users\ha684\.cache\huggingface\hub"
    r"\models--sentence-transformers--all-MiniLM-L6-v2\snapshots"
    r"\1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
)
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
    s = s.replace("‐", "-").replace("‑", "-").replace("­", "")
    return re.sub(r"\s+", " ", s).strip().lower()


def tokens(s):
    return [t for t in re.findall(r"[a-z0-9]+", norm(s)) if t not in STOP]


def load_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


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


def embed_questions(texts):
    import torch
    from tokenizers import Tokenizer
    from transformers import AutoModel

    tok = Tokenizer.from_file(SNAP + r"\tokenizer.json")
    tok.enable_truncation(max_length=256)
    tok.enable_padding(pad_id=0, pad_token="[PAD]")
    model = AutoModel.from_pretrained(SNAP).eval()
    vecs = []
    for s in range(0, len(texts), 64):
        enc = tok.encode_batch(texts[s : s + 64])
        ids = torch.tensor([e.ids for e in enc])
        mask = torch.tensor([e.attention_mask for e in enc])
        with torch.no_grad():
            out = model(input_ids=ids, attention_mask=mask).last_hidden_state
        m = mask.unsqueeze(-1).float()
        vecs.append(((out * m).sum(1) / m.sum(1)).numpy())
    return np.vstack(vecs).astype(np.float32)


def deep_pool(sims_row, bm_scores, fused):
    dense = list(np.argsort(-sims_row, kind="stable")[:100])
    if not fused:
        return dense
    bm = list(np.argsort(-bm_scores, kind="stable")[:100])
    rrf = {}
    for rank, i in enumerate(dense, 1):
        rrf[int(i)] = rrf.get(int(i), 0) + 1 / (60 + rank)
    for rank, i in enumerate(bm, 1):
        rrf[int(i)] = rrf.get(int(i), 0) + 1 / (60 + rank)
    drank = {int(i): r for r, i in enumerate(dense)}
    return sorted(rrf, key=lambda i: (-rrf[i], drank.get(i, 999)))[:100]


def analyze(name, questions, chunk_sets, qemb, traces):
    """questions: id/paper/question/facts_norm list.
    chunk_sets: rung -> (chunks, emb). traces: rung -> qid -> chunk_ids top10."""
    out = {}
    # bearing chunk sets per fact, per chunk-set key (r0 chunks / r3 chunks)
    bearing_chunks = {}
    for key, (chunks, emb) in chunk_sets.items():
        norms = [norm(c["text"]) for c in chunks]
        bc = []
        for qi, q in enumerate(questions):
            per_fact = []
            for fn in q["facts_norm"]:
                per_fact.append({i for i, cn in enumerate(norms) if fn and fn in cn})
            bc.append(per_fact)
            if qi % 300 == 0:
                log(name, key, "bearing scan", qi)
        bearing_chunks[key] = bc
        log(name, key, "bearing scan done")
    for rung in ["R0", "R1", "R2", "R3"]:
        key = "r3" if rung == "R3" else "r0"
        chunks, emb = chunk_sets[key]
        cid = {c["chunk_id"]: i for i, c in enumerate(chunks)}
        en = emb / np.linalg.norm(emb, axis=1, keepdims=True)
        qn = qemb / np.linalg.norm(qemb, axis=1, keepdims=True)
        sims = qn @ en.T
        bm = BM25([tokens(c["text"]) for c in chunks]) if rung in ("R2", "R3") else None
        n_facts = sum(len(q["facts_norm"]) for q in questions)
        top_hits = pool_hits = {25: 0, 50: 0, 100: 0}
        pool_hits = {25: 0, 50: 0, 100: 0}
        top_hits = 0
        hit_q = 0
        mrr_q = 0.0
        mrr_fact = 0.0
        oracle_hits = 0
        sealed_pool25_hits = 0
        has_sealed_pool = False
        for qi, q in enumerate(questions):
            bc = bearing_chunks[key][qi]
            top = [cid[x] for x in traces[rung][q["id"]]["chunk_ids"]]
            ranks = []
            for fi, s in enumerate(bc):
                r = next((j + 1 for j, i in enumerate(top) if i in s), None)
                ranks.append(r)
                if r:
                    top_hits += 1
                    mrr_fact += 1 / r
            first = min([r for r in ranks if r], default=None)
            if first:
                hit_q += 1
                mrr_q += 1 / first
            pool = deep_pool(sims[qi], bm.scores(q["question"]) if bm else None, bm is not None)
            for d in (25, 50, 100):
                ps = set(pool[:d])
                pool_hits[d] += sum(1 for s in bc if s & ps)
            sp = traces[rung][q["id"]].get("pool_chunk_ids")
            if sp:
                has_sealed_pool = True
                ps = {cid[x] for x in sp}
                sealed_pool25_hits += sum(1 for s in bc if s & ps)
            # oracle greedy cover, up to 10 chunks
            uncovered = set(range(len(bc)))
            cand = {}
            for fi in uncovered:
                for i in bc[fi]:
                    cand.setdefault(i, set()).add(fi)
            for _ in range(10):
                if not uncovered or not cand:
                    break
                best = max(cand, key=lambda i: len(cand[i] & uncovered))
                gain = cand[best] & uncovered
                if not gain:
                    break
                uncovered -= gain
                del cand[best]
            oracle_hits += len(bc) - len(uncovered)
        nf = float(n_facts)
        out[rung] = {
            "n_questions": len(questions),
            "n_facts": n_facts,
            "top10_bearing_fact_rate": round(top_hits / nf, 4),
            "top10_bearing_hits": top_hits,
            "hit_at_10_question_rate": round(hit_q / len(questions), 4),
            "mrr_first_bearing_chunk_question": round(mrr_q / len(questions), 4),
            "mrr_fact_level_s3": round(mrr_fact / nf, 4),
            "oracle_at_10_greedy_lower_bound_fact_rate": round(oracle_hits / nf, 4),
            "oracle_at_10_hits": oracle_hits,
            "pool_bearing_recall": {str(d): round(pool_hits[d] / nf, 4) for d in (25, 50, 100)},
            "pool_bearing_hits": {str(d): pool_hits[d] for d in (25, 50, 100)},
            "pool_type": "fused dense+BM25 RRF" if rung in ("R2", "R3") else "dense only",
            "reranker_loss_at_25": round(pool_hits[25] / nf - top_hits / nf, 4),
        }
        if has_sealed_pool:
            out[rung]["sealed_pool25_bearing_recall"] = round(sealed_pool25_hits / nf, 4)
            out[rung]["sealed_pool25_hits"] = sealed_pool25_hits
        log(name, rung, out[rung])
    return out


# ---------- QASPER ----------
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
                k = norm(s or "")
                if k and k not in seen:
                    seen.add(k)
                    ev.append(s)
        if ev:
            q_questions.append(
                {
                    "id": q["question_id"],
                    "paper": pid,
                    "question": q["question"],
                    "facts_norm": [norm(f) for f in ev],
                }
            )
log("qasper questions", len(q_questions), "facts", sum(len(q["facts_norm"]) for q in q_questions))
q_chunks0 = load_jsonl(QDIR / "chunks_r0.jsonl")
q_chunks3 = load_jsonl(QDIR / "chunks_r3.jsonl")
q_traces = {}
for rung in ["R0", "R1", "R2", "R3"]:
    rows = load_jsonl(REPO / f"evaluation/results/traces_{rung}_qasper.jsonl")
    q_traces[rung] = {r["qid"]: r for r in rows}
qasper = analyze(
    "qasper",
    q_questions,
    {
        "r0": (q_chunks0, np.load(QDIR / "emb_r0.npy")),
        "r3": (q_chunks3, np.load(QDIR / "emb_r3.npy")),
    },
    np.load(QDIR / "emb_questions.npy"),
    q_traces,
)

# ---------- HOLD ----------
hold_rows = [
    r for r in load_jsonl(REPO / "evaluation/frozen/holdout_questions.jsonl") if r["answerable"]
]
ann = {
    a["fact_id"]: a for a in load_jsonl(REPO / "evaluation/annotations/evidence_sentences.jsonl")
}
h_questions = []
for r in hold_rows:
    facts = []
    for fi in range(len(r["key_facts"])):
        a = ann.get(f"{r['id']}#{fi}") or ann.get(f"{r['id']}_{fi}")
        sent = ""
        if a:
            sent = a.get("sentence") or a.get("evidence_sentence") or a.get("text") or ""
        facts.append(norm(sent))
    h_questions.append(
        {"id": r["id"], "paper": r["paper_id"], "question": r["question"], "facts_norm": facts}
    )
log(
    "hold questions",
    len(h_questions),
    "facts",
    sum(len(q["facts_norm"]) for q in h_questions),
    "empty facts",
    sum(1 for q in h_questions for f in q["facts_norm"] if not f),
)
h_chunks0 = load_jsonl(REPO / "corpus/chunks_r0.jsonl")
h_chunks3 = load_jsonl(REPO / "corpus/chunks_r3.jsonl")
h_traces = {}
for rung in ["R0", "R1", "R2", "R3"]:
    rows = load_jsonl(REPO / f"evaluation/results/traces_{rung}_hold.jsonl")
    h_traces[rung] = {r["qid"]: r for r in rows}
hold = analyze(
    "hold",
    h_questions,
    {
        "r0": (h_chunks0, np.load(REPO / "corpus/embeddings_r0.npy")),
        "r3": (h_chunks3, np.load(REPO / "corpus/embeddings_r3.npy")),
    },
    embed_questions([q["question"] for q in h_questions]),
    h_traces,
)

# verification vs sealed bearing hits
checks = {
    "qasper_top10_hits_expected": {"R0": 403, "R1": 481, "R2": 610, "R3": 768},
    "qasper_top10_hits_observed": {r: qasper[r]["top10_bearing_hits"] for r in qasper},
    "hold_top10_hits_expected": {"R0": 53, "R1": 62, "R2": 71, "R3": 77},
    "hold_top10_hits_observed": {r: hold[r]["top10_bearing_hits"] for r in hold},
}
log("CHECKS", checks)

r3 = qasper["R3"]
gain = round(r3["pool_bearing_recall"]["100"] - r3["pool_bearing_recall"]["25"], 4)
trigger = {
    "rule": "QASPER R3 pool@100-pool@25>=0.06 AND reranker_loss@25>=0.06",
    "pool_gain_100_minus_25": gain,
    "reranker_loss_at_25": r3["reranker_loss_at_25"],
    "fires": bool(gain >= 0.06 and r3["reranker_loss_at_25"] >= 0.06),
    "outcome": "R10 NOT RUN - stopped for Claude review per sequence",
}
trigger["formal_outcome"] = (
    "trigger fired; R10 held for Claude review"
    if trigger["fires"]
    else "capped by diagnostics: no run"
)
summary = {
    "milestone": "A4.1 headroom (Addendum A4 v2, 7b231b3)",
    "definitions": {
        "hit_at_10": "fraction of questions with >=1 bearing fact in sealed top-10",
        "mrr": "question-level reciprocal rank of first bearing chunk in top-10; fact-level S3 also reported",
        "oracle_at_10": "greedy cover over all chunks bearing >=1 fact, max 10 chunks; lower bound on oracle",
        "pool": "R0/R1 dense depth100; R2/R3 dense+BM25 depth100 RRF k=60 fused; top25/50/100, no rerank",
        "reranker_loss_at_25": "pool25 bearing fact rate - top10 bearing fact rate (S3)",
    },
    "qasper": qasper,
    "hold": hold,
    "verification": checks,
    "r10_trigger": trigger,
}
out_path = REPO / "reports/A4-1-summary.json"
out_path.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
sha = hashlib.sha256(out_path.read_bytes()).hexdigest()
with (REPO / "reports/ledger.jsonl").open("a", encoding="utf-8", newline="\n") as f:
    f.write(
        json.dumps(
            {
                "ts": datetime.now(timezone.utc).isoformat(),
                "milestone": "A4.1-HEADROOM",
                "file": "reports/A4-1-summary.json",
                "sha256": sha,
            }
        )
        + "\n"
    )
log("SUMMARY WRITTEN", sha)
print(json.dumps(summary, indent=1))
