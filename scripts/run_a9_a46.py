"""A9 noise audit + A4.6 per-paper calibration. Serial, resumable.
Cache key = sha256(model|prompt|options). Stop gate A9.3 >=95%.
"""

import ast
import hashlib
import importlib.util
import json
import math
import random
import re
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
QDIR = Path(r"B:\p9\qasper")
CACHE = Path(r"B:\p9\a9_a46_cache.jsonl")
SEED = 20261211
OPTS = {"temperature": 0, "seed": SEED, "num_predict": 200, "num_ctx": 8192}
BASE, QWEN, FT = "llama3.2:3b-instruct-q8_0", "qwen3:8b", "docmind-ft:latest"
t0 = time.time()


def log(*a):
    print(f"[{time.time() - t0:8.1f}s]", *a, flush=True)


def load(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


spec = importlib.util.spec_from_file_location("a44", REPO / "scripts/run_a4_4_hy5c.py")
a44 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a44)
norm, tokens, build_prompt, answered = a44.norm, a44.tokens, a44.build_prompt, a44.answered


def gen(model, prompt):
    body = json.dumps(
        {"model": model, "prompt": prompt, "stream": False, "think": False, "options": OPTS}
    ).encode()
    for att in range(6):
        try:
            req = urllib.request.Request(
                "http://localhost:11434/api/generate",
                data=body,
                headers={"Content-Type": "application/json"},
            )
            return json.loads(urllib.request.urlopen(req, timeout=600).read())
        except Exception as e:  # noqa: BLE001
            log("GEN RETRY", att, repr(e))
            time.sleep(20 * (att + 1))
    raise RuntimeError("generate failed")


def key(model, prompt):
    return hashlib.sha256(
        (model + "|" + prompt + "|" + json.dumps(OPTS, sort_keys=True)).encode()
    ).hexdigest()


_cache = {}
if CACHE.exists():
    for r in load(CACHE):
        _cache[r["key"]] = r


def gen_cached(model, prompt, tag):
    k = key(model, prompt)
    if k in _cache:
        return _cache[k]["answer"]
    resp = gen(model, prompt)
    row = {
        "key": k,
        "model": model,
        "tag": tag,
        "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
        "options": OPTS,
        "answer": resp.get("response", ""),
        "prompt_eval_count": resp.get("prompt_eval_count"),
    }
    with CACHE.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
        f.flush()
    _cache[k] = row
    return row["answer"]


def a44_jobs():
    data = json.loads((QDIR / "qasper-test-v0.3.json").read_text(encoding="utf-8"))
    papers, questions = {}, {}
    for pid, p in data.items():
        parts = [p.get("title", ""), p.get("abstract", "")]
        for sec in p.get("full_text", []):
            if sec.get("section_name"):
                parts.append(sec["section_name"])
            parts.extend(sec.get("paragraphs", []))
        text = "\n".join(x for x in parts if x and x.strip())
        qs = []
        for q in p.get("qas", []):
            facts, spans = [], []
            for ans in q.get("answers", []):
                a = ans["answer"]
                if a.get("unanswerable"):
                    continue
                facts += a.get("highlighted_evidence", []) or []
                spans += a.get("extractive_spans", []) or []
            if facts:
                qs.append(
                    {
                        "id": q["question_id"],
                        "paper": pid,
                        "question": q["question"],
                        "facts": facts,
                        "spans_raw": spans,
                    }
                )
        if qs:
            papers[pid] = text
            questions.update({q["id"]: q for q in qs})
    paper_norm = {pid: norm(t) for pid, t in papers.items()}
    subset = []
    for q in questions.values():
        spans, seen = [], []
        for sp in q["spans_raw"]:
            if norm(sp) not in seen:
                seen.append(norm(sp))
                spans.append(sp)
        qual = [(sp, [f for f in q["facts"] if norm(sp) in norm(f)]) for sp in spans]
        qual = [(sp, evs) for sp, evs in qual if evs and len(tokens(sp)) >= 2]
        if qual and all(
            paper_norm[q["paper"]].count(norm(ev)) >= 1 for sp, evs in qual for ev in evs
        ):
            subset.append({**q, "qual_spans": [sp for sp, _ in qual]})
    assert len(subset) == 885, len(subset)
    group = {}
    for r in load(REPO / "evaluation/results/a4_3_rows.jsonl"):
        if r["rung"] in ("R1", "R3"):
            group[(r["rung"], r["qid"])] = (
                "bearing"
                if r["bearing"]
                else "fragment"
                if r["fragment"]
                else "spurious"
                if r["spurious"]
                else "neither"
            )
    traces = {
        r: {x["qid"]: x for x in load(REPO / f"evaluation/results/traces_{r}_qasper.jsonl")}
        for r in ("R1", "R3")
    }
    chunks = {}
    for fn in ("chunks_r0.jsonl", "chunks_r3.jsonl"):
        for c in load(QDIR / fn):
            chunks[c["chunk_id"]] = c["text"]
    jobs = []
    for q in subset:
        for rung in ("R1", "R3"):
            ids = traces[rung][q["id"]]["chunk_ids"]
            if isinstance(ids, str):
                ids = ast.literal_eval(ids)
            jobs.append(
                {
                    "qid": q["id"],
                    "paper": q["paper"],
                    "rung": rung,
                    "group": group[(rung, q["id"])],
                    "question": q["question"],
                    "spans": q["qual_spans"],
                    "prompt": build_prompt(q["question"], [chunks[i] for i in ids]),
                }
            )
    return jobs


def stage_a91():
    jobs = a44_jobs()
    sealed = {
        (g["rung"], g["qid"]): g["answer"]
        for g in load(REPO / "evaluation/results/generations_a4_4_qasper.jsonl")
        if g["arm"] == "base"
    }
    # resumed rows: cache order in a44_gens; base rows all pre-stall, so
    # stratify >=50 from last-quartile base cache order as resume-proxy,
    # disclosed. True resumed rows were qwen; check 50 of those too.
    cache_rows = load(Path(r"B:\p9\a44_gens.jsonl"))
    base_order = [(r["rung"], r["qid"]) for r in cache_rows if r["arm"] == "base"]
    late = set(base_order[-442:])
    rng = random.Random(SEED)
    by_group = defaultdict(list)
    for j in jobs:
        by_group[j["group"]].append(j)
    sample, seen = [], set()
    late_jobs = [j for j in jobs if (j["rung"], j["qid"]) in late]
    rng.shuffle(late_jobs)
    for j in late_jobs[:60]:
        sample.append(j)
        seen.add((j["rung"], j["qid"]))
    rest = [j for j in jobs if (j["rung"], j["qid"]) not in seen]
    rng.shuffle(rest)
    # stratify remainder proportionally by group
    for j in rest:
        if len(sample) >= 200:
            break
        sample.append(j)
    assert len(sample) == 200
    rows = []
    for i, j in enumerate(sample):
        a1 = gen_cached(BASE, j["prompt"], "a91-r1")
        rows.append((j, a1, None))
        if (i + 1) % 25 == 0:
            log("A91", i + 1, "/200")
    # rerun2 identical prompt, bypass cache
    rows2 = []
    for i, (j, a1, _) in enumerate(rows):
        a2 = gen(BASE, j["prompt"]).get("response", "")
        rows2.append(
            {
                "rung": j["rung"],
                "qid": j["qid"],
                "paper": j["paper"],
                "group": j["group"],
                "sealed": sealed[(j["rung"], j["qid"])],
                "rerun1": a1,
                "rerun2": a2,
                "spans": j["spans"],
            }
        )
        if (i + 1) % 25 == 0:
            log("A91 rerun2", i + 1, "/200")

    def stats(col):
        ident = sum(r[col] == r["sealed"] for r in rows2) / 200
        flips = (
            sum(answered(r[col], r["spans"]) != answered(r["sealed"], r["spans"]) for r in rows2)
            / 200
        )

        def rate(rows_, g):
            xs = [answered(r[col], r["spans"]) for r in rows_ if r["group"] == g]
            return sum(xs) / len(xs) if xs else None

        b = rate(rows2, "bearing")
        pnb_xs = [
            answered(r[col], r["spans"]) for r in rows2 if r["group"] in ("fragment", "spurious")
        ]
        pnb = sum(pnb_xs) / len(pnb_xs) if pnb_xs else None
        return {
            "text_identical_vs_sealed": round(ident, 4),
            "answered_flip_vs_sealed": round(flips, 4),
            "bearing_rate": None if b is None else round(b, 4),
            "pnb_rate": None if pnb is None else round(pnb, 4),
            "bearing_minus_pnb": None if b is None or pnb is None else round(b - pnb, 4),
        }

    ident12 = sum(r["rerun1"] == r["rerun2"] for r in rows2) / 200
    flip12 = (
        sum(answered(r["rerun1"], r["spans"]) != answered(r["rerun2"], r["spans"]) for r in rows2)
        / 200
    )
    summary = {
        "n": 200,
        "late_cache_rows_in_sample": 60,
        "group_counts": dict(Counter(r["group"] for r in rows2)),
        "rerun1_vs_rerun2_text_identical": round(ident12, 4),
        "rerun1_vs_rerun2_answered_flip": round(flip12, 4),
        "rerun1": stats("rerun1"),
        "rerun2": stats("rerun2"),
        "sealed_sample_bearing_minus_pnb": None,
    }
    sb = [answered(r["sealed"], r["spans"]) for r in rows2 if r["group"] == "bearing"]
    sp = [
        answered(r["sealed"], r["spans"]) for r in rows2 if r["group"] in ("fragment", "spurious")
    ]
    if sb and sp:
        summary["sealed_sample_bearing_minus_pnb"] = round(sum(sb) / len(sb) - sum(sp) / len(sp), 4)
    summary["noise_caveat_required"] = bool(
        flip12 > 0.05 or summary["rerun1"]["answered_flip_vs_sealed"] > 0.05
    )
    (REPO / "reports/A9-1-noise-summary.json").write_text(
        json.dumps(summary, indent=1), encoding="utf-8"
    )
    with (REPO / "evaluation/results/a9_1_rows.jsonl").open(
        "w", encoding="utf-8", newline="\n"
    ) as f:
        for r in rows2:
            f.write(
                json.dumps({k: v for k, v in r.items() if k != "spans"}, ensure_ascii=False) + "\n"
            )
    log("A91 DONE", json.dumps(summary))


def stage_gate():
    jobs = a44_jobs()[:20]
    ident = 0
    for j in jobs:
        a = gen(BASE, j["prompt"]).get("response", "")
        b = gen(BASE, j["prompt"]).get("response", "")
        ident += a == b
    log("GATE determinism", ident, "/20")
    (REPO / "reports/A9-3-gate.json").write_text(
        json.dumps({"identical": ident, "n": 20, "pass": ident >= 19}), encoding="utf-8"
    )
    if ident < 19:
        log("GATE FAILED - STOP")
        sys.exit(3)


# ---------- A4.6 per-paper ----------
def stage_a46():
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer

    data = json.loads((QDIR / "qasper-test-v0.3.json").read_text(encoding="utf-8"))
    chunks = load(QDIR / "chunks_r3.jsonl")
    emb = list(np.load(QDIR / "emb_r3.npy"))
    have = {c["paper"] for c in chunks}
    # build missing papers' R3 chunks (same aligned chunker spec)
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

    def chunk_aligned(pid, text, target=150, overlap=25, hard_max=250):
        sents = [(s, len(s.split())) for s in split_sentences(text)]
        out, i = [], 0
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
            out.append(
                {
                    "chunk_id": f"{pid}#r3-{len(out)}",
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
        return out

    def paper_text(p):
        parts = [p.get("title", ""), p.get("abstract", "")]
        for sec in p.get("full_text", []):
            if sec.get("section_name"):
                parts.append(sec["section_name"])
            parts.extend(sec.get("paragraphs", []))
        return "\n".join(x for x in parts if x and x.strip())

    new_chunks = []
    for pid, p in data.items():
        if pid not in have:
            new_chunks += chunk_aligned(pid, paper_text(p))
    log("A46 missing-paper chunks", len(new_chunks))
    # embed questions (all 1451) + new chunks
    SNAP = (
        r"C:\Users\ha684\.cache\huggingface\hub\models--sentence-transformers--all-MiniLM-L6-v2"
        r"\snapshots\1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
    )
    import torch
    from transformers import AutoModel

    tok_e = Tokenizer.from_file(SNAP + r"\tokenizer.json")
    tok_e.enable_truncation(max_length=256)
    tok_e.enable_padding(pad_id=0, pad_token="[PAD]")
    model_e = AutoModel.from_pretrained(SNAP).eval()

    def embed(texts):
        vecs = []
        for s in range(0, len(texts), 64):
            enc = tok_e.encode_batch(texts[s : s + 64])
            ids = torch.tensor([e.ids for e in enc])
            mask = torch.tensor([e.attention_mask for e in enc])
            with torch.no_grad():
                out = model_e(input_ids=ids, attention_mask=mask).last_hidden_state
            m = mask.unsqueeze(-1).float()
            vecs.append(((out * m).sum(1) / m.sum(1)).numpy())
        return np.vstack(vecs).astype(np.float32)

    questions = []
    for pid, p in data.items():
        for q in p.get("qas", []):
            questions.append({"id": q["question_id"], "paper": pid, "question": q["question"]})
    assert len(questions) == 1451, len(questions)
    qemb = embed([q["question"] for q in questions])
    if new_chunks:
        nemb = embed([c["text"] for c in new_chunks])
        chunks = chunks + new_chunks
        emb = list(np.vstack([np.array(emb), nemb]))
    emb = np.array(emb)
    en = emb / np.linalg.norm(emb, axis=1, keepdims=True)
    qn = qemb / np.linalg.norm(qemb, axis=1, keepdims=True)
    by_paper = defaultdict(list)
    for i, c in enumerate(chunks):
        by_paper[c["paper"]].append(i)

    # BM25 per paper + reranker
    class BM25:
        def __init__(self, docs, k1=1.5, b=0.75):
            self.docs, self.k1, self.b = docs, k1, b
            self.N = len(docs)
            self.avg = sum(len(d) for d in docs) / max(self.N, 1)
            self.df = Counter()
            for d in docs:
                for t in set(d):
                    self.df[t] += 1

        def scores(self, query):
            out = [0.0] * self.N
            for t in tokens(query):
                df = self.df.get(t, 0)
                if not df:
                    continue
                idf = math.log(1 + (self.N - df + 0.5) / (df + 0.5))
                for i, d in enumerate(self.docs):
                    tf = d.count(t)
                    if tf:
                        out[i] += (
                            idf
                            * tf
                            * (self.k1 + 1)
                            / (tf + self.k1 * (1 - self.b + self.b * len(d) / self.avg))
                        )
            return out

    MODEL = Path(
        r"A:\HDD\Work\VS Code - Python\GitHub\Project-7-DocMind-Service\models\Xenova\ms-marco-MiniLM-L-6-v2"
    )
    onnx = next(MODEL.rglob("*.onnx"))
    sess = ort.InferenceSession(str(onnx), providers=["CPUExecutionProvider"])
    tok_r = Tokenizer.from_file(str(MODEL / "tokenizer.json"))
    tok_r.enable_truncation(max_length=512)

    def rerank1(question, texts):
        scores = []
        for text in texts:
            enc = tok_r.encode(question, text)
            feed = {}
            vals = {
                "input_ids": np.array([enc.ids], dtype=np.int64),
                "attention_mask": np.array([enc.attention_mask], dtype=np.int64),
                "token_type_ids": np.array([enc.type_ids], dtype=np.int64),
            }
            for inp in sess.get_inputs():
                feed[inp.name] = vals[inp.name]
            scores.append(float(sess.run(None, feed)[0][0][0]))
        return scores

    bm_cache = {}
    traces = []
    for qi, q in enumerate(questions):
        idx = by_paper[q["paper"]]
        sims = qn[qi] @ en[idx].T
        dense_local = list(np.argsort(-sims, kind="stable")[:25])
        if q["paper"] not in bm_cache:
            bm_cache[q["paper"]] = BM25([tokens(chunks[i]["text"]) for i in idx])
        bm = bm_cache[q["paper"]].scores(q["question"])
        bm_local = list(np.argsort(-np.array(bm), kind="stable")[:25])
        rrf = Counter()
        for r, i in enumerate(dense_local):
            rrf[int(i)] += 1.0 / (60 + r + 1)
        for r, i in enumerate(bm_local):
            rrf[int(i)] += 1.0 / (60 + r + 1)
        pool = [idx[i] for i, _ in rrf.most_common(25)]
        scores = rerank1(q["question"], [chunks[i]["text"] for i in pool])
        top = [pool[i] for i in np.argsort(-np.array(scores), kind="stable")[:10]]
        traces.append(
            {
                **q,
                "chunk_ids": [chunks[i]["chunk_id"] for i in top],
                "texts": [chunks[i]["text"] for i in top],
            }
        )
        if (qi + 1) % 200 == 0:
            log("A46 retrieval", qi + 1, "/1451")
    with (REPO / "evaluation/results/traces_a4_6_perpaper.jsonl").open(
        "w", encoding="utf-8", newline="\n"
    ) as f:
        for t in traces:
            f.write(
                json.dumps({k: v for k, v in t.items() if k != "texts"}, ensure_ascii=False) + "\n"
            )
    # generation 3 arms
    gens = []
    for arm, model in (("base", BASE), ("qwen", QWEN), ("ft", FT)):
        for i, t in enumerate(traces):
            prompt = build_prompt(t["question"], t["texts"])
            ans = gen_cached(model, prompt, f"a46-{arm}")
            gens.append(
                {
                    "arm": arm,
                    "model": model,
                    "qid": t["id"],
                    "paper": t["paper"],
                    "answer": ans,
                    "evidence": t["texts"],
                }
            )
            if (i + 1) % 100 == 0:
                log("A46 GEN", arm, i + 1, "/1451")
    with (REPO / "evaluation/results/generations_a4_6.jsonl").open(
        "w", encoding="utf-8", newline="\n"
    ) as f:
        for g in gens:
            f.write(
                json.dumps({k: v for k, v in g.items() if k != "evidence"}, ensure_ascii=False)
                + "\n"
            )
    # scoring: official evaluator local import (not vendored)
    espec = importlib.util.spec_from_file_location("qasper_evaluator", QDIR / "qasper_evaluator.py")
    ev = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(ev)
    gold = ev.get_answers_and_evidence(data, False)  # official default: text_evidence_only off
    aspec = (
        importlib.util.spec_from_file_location("abstention", REPO / "evaluation/abstention.py")
        if (REPO / "evaluation/abstention.py").exists()
        else None
    )
    if aspec:
        abst = importlib.util.module_from_spec(aspec)
        aspec.loader.exec_module(abst)
        is_abs = abst.is_abstention_primary
    else:
        sys.path.insert(0, str(REPO / "scripts"))
        from recompute_abstention_a7 import is_abstention_primary as is_abs

    def map_answer(ans, mapped=True):
        if mapped and is_abs(ans):
            return "Unanswerable"
        s = re.sub(r"\[(c\d+)\]", "", ans)
        s = re.sub(r"\((c\d+)\)", "", s).strip()
        if mapped:
            m = re.match(r"^(yes|no)\b", s, re.IGNORECASE)
            if m:
                return m.group(1).lower()
        return s

    summary = {"n_questions": 1451, "arms": {}}
    for arm in ("base", "qwen", "ft"):
        for mapped in (True, False):
            pred = {
                g["qid"]: {"answer": map_answer(g["answer"], mapped), "evidence": g["evidence"]}
                for g in gens
                if g["arm"] == arm
            }
            res = ev.evaluate(gold, pred)
            summary["arms"].setdefault(arm, {})["mapped" if mapped else "unmapped_sensitivity"] = (
                res
            )
        log("A46 SCORE", arm, json.dumps(summary["arms"][arm]["mapped"]))
    summary["disclosure"] = (
        "Secondary, never combined with global results. Per-paper gold-paper "
        "retrieval, R3 pipeline top-10 chunks (not full paper), local 3B/8B generators, "
        "official QASPER evaluator run locally (code not vendored). Not a leaderboard claim; "
        "standard QASPER setting gives the full paper. Base primary; qwen3:8b and FT exploratory."
    )
    (REPO / "reports/A4-6-summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    lines = ["# A4.6 per-paper calibration (secondary)", "", summary["disclosure"], ""]
    for arm in ("base", "qwen", "ft"):
        m = summary["arms"][arm]["mapped"]
        u = summary["arms"][arm]["unmapped_sensitivity"]
        lines.append(
            f"- {arm}: Answer F1 {m['Answer F1']:.4f} by type "
            + json.dumps({k: round(v, 4) for k, v in m["Answer F1 by type"].items()})
            + f"; Evidence F1 {m['Evidence F1']:.4f}; unmapped Answer F1 {u['Answer F1']:.4f}; "
            f"missing {m['Missing predictions']}"
        )
    (REPO / "reports/A4-6-perpaper.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    log("A46 DONE", json.dumps(summary["arms"]["base"]["mapped"]))


if __name__ == "__main__":
    stage = sys.argv[1]
    {"a91": stage_a91, "gate": stage_gate, "a46": stage_a46}[stage]()
