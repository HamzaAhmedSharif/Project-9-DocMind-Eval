# A2 quality ladder — stronger components (Addendum A2, c4555fc)

Pre-registered before any A2 result; Hamza approved 2026-12-21.
One variable per rung on top of sealed R3. QASPER (414 papers,
1,353 questions, 3,937 facts) primary; HOLD (84 questions, 85
facts) secondary descriptive. Bearing recall@10 primary, unit
question, paired paper-cluster bootstrap 10,000, seed 20261211,
floor 0.03, three-valued verdicts. All three rungs ran regardless.

Models: R4 embedder BAAI/bge-small-en-v1.5 (revision
5c38ec7c405ec4b44b94cc5a9bb96e735b38267a, official HF repo);
R5 reranker BAAI/bge-reranker-base batch-1 (official HF repo
files, model.safetensors 1,112,206,140 bytes); R6 HyDE qwen3:8b
think-off, temperature 0, seed 20261211 via Ollama (1,437
passages cached locally, sha256 in summary; passage text not
committed). Retrieval query for R6 = question + passage for dense
and BM25; reranker scored the original question.

## QASPER bearing@10

| Rung | Bearing | 95% CI | Fact hits |
|---|---|---|---|
| R3 sealed (MiniLM+MiniLM) | 0.216 | [0.195, 0.237] | 768/3,937 |
| R4 bge-small embedder | 0.222 | [0.201, 0.244] | 782/3,937 |
| R5 bge-reranker-base | 0.210 | [0.191, 0.230] | 732/3,937 |
| R6 HyDE | 0.179 | [0.161, 0.198] | 640/3,937 |

- HY7 (R4 vs R3): +0.006 [-0.002, 0.015] — **REFUTED at the
  pre-registered floor** (0.03). A stronger embedder alone does
  not materially climb bearing on this ladder.
- HY8 (R5 vs R4): -0.012 [-0.022, -0.002] — **REFUTED at the
  floor**; point estimate is negative.
- HY9 (R6 vs R5): -0.031 [-0.046, -0.016] — **REFUTED at the
  floor**; HyDE with a local 8B hurt bearing here.

Presence equals bearing on QASPER at every rung (A1 structural
caveat unchanged).

## HOLD descriptive (n=85, cannot resolve 0.03; not verdicted)

Bearing: R3 sealed 77/85 (0.906); R4 78/85 (0.917); R5 81/85
(0.952); R6 76/85 (0.893). Presence (accept-pattern regex):
R4 83/85, R5 84/85, R6 82/85. Direction on HOLD differs from
QASPER for R5 — stated, not reconciled; HOLD is too small to
verdict these deltas.

## Cost

Rerank latency per question (mean, QASPER): R4 0.234 s,
R5 0.297 s, R6 0.333 s (plus HyDE generation ~3.1 s/question
offline, cached). Index: QASPER 11,905 chunks, embedding matrix
18,286,080 bytes at dim 384 (same dim as MiniLM); HOLD 1,511
chunks, 2,320,896 bytes. Quality did not climb; cost rose.

## Reading

The binding constraint on absolute bearing is not embedder or
reranker size within this free local class, and HyDE passages
from a small local model actively hurt. The ladder's confirmed
gains remain hybrid retrieval (HY1/HY1b) and sentence-aligned
chunking (HY3b); component swaps are refuted at the 0.03 floor.
Traces: evaluation/results/traces_R{4,5,6}_{qasper,hold}.jsonl,
hashes in reports/ledger.jsonl; summary reports/A2-summary.json;
runner scripts/run_a2_quality.py.
