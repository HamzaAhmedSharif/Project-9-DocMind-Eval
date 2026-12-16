"""E2 retrieval runner: R0 dense top-10; R1 dense top-25 ->
batch-1 rerank -> top-10. Presence + bearing scoring.
Usage: run_retrieval.py --rung R0|R1 --set hold|control
"""

import argparse
import importlib.util
import json
import re
import unicodedata
from pathlib import Path

import numpy as np
from fastembed import TextEmbedding
from fastembed.rerank.cross_encoder import TextCrossEncoder

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("\u2010", "-").replace("\u2011", "-").replace("\u00ad", "")
    return re.sub(r"\s+", " ", s).strip().lower()


def load_jsonl(path):
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rung", choices=["R0", "R1"], required=True)
    ap.add_argument("--set", choices=["hold", "control"], required=True)
    args = ap.parse_args()

    if args.set == "hold":
        chunks = load_jsonl(REPO / "corpus/chunks_r0.jsonl")
        emb = np.load(REPO / "corpus/embeddings_r0.npy")
        rows = [
            r
            for r in load_jsonl(REPO / "evaluation/frozen/holdout_questions.jsonl")
            if r.get("answerable")
        ]
        questions = [
            {
                "id": r["id"],
                "question": r["question"],
                "facts": [
                    {"accept": f.get("accept", []), "verbatim": f.get("verbatim", "")}
                    for f in r.get("key_facts", [])
                ],
            }
            for r in rows
        ]
        ann = {
            a["fact_id"]: a
            for a in load_jsonl(REPO / "evaluation/annotations/evidence_sentences.jsonl")
        }
    else:
        chunks = load_jsonl(REPO / "corpus/chunks_control_r0.jsonl")
        emb = np.load(REPO / "corpus/embeddings_control_r0.npy")
        spec = importlib.util.spec_from_file_location(
            "p7q", REPO / "evaluation/frozen/p7_questions.py"
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        questions = [
            {
                "id": q["id"],
                "question": q["question"],
                "facts": [
                    {"accept": [f["answer_regex"]], "verbatim": f["fact"]}
                    for f in q.get("key_facts", [])
                ],
            }
            for q in mod.QUESTIONS
            if q.get("type") == "doc"
        ]
        ann = {
            a["fact_id"]: a
            for a in load_jsonl(REPO / "evaluation/annotations/control_evidence_sentences.jsonl")
        }

    emb_n = emb / np.linalg.norm(emb, axis=1, keepdims=True)
    embedder = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")
    qemb = np.array(list(embedder.embed([q["question"] for q in questions])), dtype=np.float32)
    qemb_n = qemb / np.linalg.norm(qemb, axis=1, keepdims=True)
    sims = qemb_n @ emb_n.T

    reranker = None
    if args.rung == "R1":
        reranker = TextCrossEncoder("Xenova/ms-marco-MiniLM-L-6-v2")

    traces, pres_hits, bear_hits, n_facts = [], 0, 0, 0
    for qi, q in enumerate(questions):
        pool = list(np.argsort(-sims[qi])[: 25 if args.rung == "R1" else 10])
        if args.rung == "R1":
            scores = []
            for idx in pool:  # batch size 1 (plan E2.1)
                s = list(reranker.rerank(q["question"], [chunks[idx]["text"]]))
                scores.append(float(s[0]))
            order = np.argsort([-s for s in scores])[:10]
            top = [pool[i] for i in order]
        else:
            top = pool
        ctx_norm = norm(" ".join(chunks[i]["text"] for i in top))
        chunk_norms = [norm(chunks[i]["text"]) for i in top]
        for fi, fact in enumerate(q["facts"]):
            n_facts += 1
            present = any(re.search(p, ctx_norm, re.IGNORECASE) for p in fact["accept"] if p)
            sent = (ann.get(f"{q['id']}#{fi}") or {}).get("sentence")
            bearing = bool(sent) and any(sent in c for c in chunk_norms)
            pres_hits += present
            bear_hits += bearing
        traces.append(
            {
                "qid": q["id"],
                "rung": args.rung,
                "set": args.set,
                "chunk_ids": [chunks[i]["chunk_id"] for i in top],
            }
        )
    print(
        f"{args.rung} {args.set}: presence {pres_hits}/{n_facts} "
        f"({pres_hits / n_facts:.3f}) bearing {bear_hits}/{n_facts} "
        f"({bear_hits / n_facts:.3f}) gap_ret "
        f"{(pres_hits - bear_hits) / n_facts:.3f}"
    )
    out = REPO / f"corpus/traces_{args.rung}_{args.set}.jsonl"
    out.write_text("\n".join(json.dumps(t) for t in traces) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
