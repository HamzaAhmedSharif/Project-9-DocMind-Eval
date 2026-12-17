"""E4.4 token-cost recompute (tokenizer truncation disabled)."""

import json
from pathlib import Path

import numpy as np
from tokenizers import Tokenizer

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
SNAP = (
    r"C:\Users\ha684\.cache\huggingface\hub"
    r"\models--sentence-transformers--all-MiniLM-L6-v2\snapshots"
    r"\1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
)
tok = Tokenizer.from_file(SNAP + r"\tokenizer.json")
tok.no_truncation()
tok.no_padding()


def load_jsonl(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


out = {}
for rung, chunkfile in (("R2", "corpus/chunks_r0.jsonl"), ("R3", "corpus/chunks_r3.jsonl")):
    by_id = {c["chunk_id"]: c["text"] for c in load_jsonl(REPO / chunkfile)}
    traces = load_jsonl(REPO / f"evaluation/results/traces_{rung}_hold.jsonl")
    totals = [sum(len(tok.encode(by_id[cid]).ids) for cid in t["chunk_ids"]) for t in traces]
    out[rung] = {"mean": round(float(np.mean(totals)), 1), "p95": int(np.percentile(totals, 95))}
print(json.dumps(out))
summary = json.loads((REPO / "reports/E4-r3-summary.json").read_text(encoding="utf-8"))
summary["ctx_tokens"] = {
    "R2_mean": out["R2"]["mean"],
    "R2_p95": out["R2"]["p95"],
    "R3_mean": out["R3"]["mean"],
    "R3_p95": out["R3"]["p95"],
}
(REPO / "reports/E4-r3-summary.json").write_text(
    json.dumps(summary, indent=1), encoding="utf-8", newline="\n"
)
print("TOKENS DONE")
