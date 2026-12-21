# A3 Architecture Ladder — sealed results (2026-12-21)

Addendum A3 committed `7c0f342` before any A3 result. Base = R3
sealed configuration (MiniLM embedder/reranker batch-1, hybrid
BM25/RRF k=60 pools 25, sentence-aligned 150w chunks, top_k=10,
global retrieval). One variable per rung; all rungs ran regardless
of outcome.

- **R7 paper routing:** papers scored by max dense chunk similarity
  (R3 chunks), top-10 papers kept, hybrid pool + rerank restricted
  to those papers' chunks.
- **R8 smaller aligned chunks:** sentence-aligned target 100 words
  (whole-sentence overlap >=25, hard max 250) on top of R7.
  QASPER chunks 11,905 -> 19,602; HOLD 1,511 -> 2,371.
- **R9 multi-query:** local qwen3:8b (think off, temp 0, seed
  20261211) generated 3 question rephrasings per question (1,437
  questions); dense+BM25 pools per variant RRF-fused k=60;
  reranker scores the original question; on top of R8. Variant
  texts kept local only (sha256 in summary).

Sets: QASPER A1 set primary (414 papers, 1,353 questions, 3,937
facts), HOLD descriptive (84 questions, 85 facts). Bearing@10,
question unit, paired paper-cluster bootstrap 10,000, seed
20261211, floor 0.03, three-valued.

## QASPER bearing@10

| Rung | Bearing | 95% CI | Fact hits |
|---|---|---|---|
| R3 sealed | 0.216 | [0.195, 0.237] | 768/3,937 |
| R7 routing | 0.195 | [0.175, 0.215] | 697/3,937 |
| R8 100w aligned | 0.175 | [0.157, 0.193] | 612/3,937 |
| R9 multi-query | 0.167 | [0.149, 0.186] | 580/3,937 |

- **HY10 R7 vs R3: REFUTED at floor** (-0.021 [-0.032, -0.010]).
- **HY11 R8 vs R7: REFUTED at floor** (-0.020 [-0.032, -0.009]).
- **HY12 R9 vs R8: REFUTED at floor** (-0.008 [-0.016, -0.000]).

Routing recall (gold paper in routed top-10) was only **0.388**
[0.359, 0.419] at R7 and 0.407 [0.376, 0.439] at R8: max-chunk
paper scoring misses the gold paper for most questions, so
restriction removes the evidence before reranking can help.
Smaller chunks and question rephrasings then compound the loss
rather than recover it. Presence equals bearing at R7 (A1
structural caveat); R8/R9 presence 0.175/0.168, essentially
bearing.

## HOLD descriptive (n=85, not verdicted)

Bearing R3 77/85 (0.905 question-unit), R7 78/85, R8 78/85,
R9 77/85. Routing recall HOLD 1.000 (R7) / 0.976 (R8) — with
only 24 papers, top-10 routing rarely excludes the gold paper,
so HOLD does not show the QASPER routing failure. Direction
differs across sets; stated, not verdicted.

## Cost

Retrieval+rerank for R7+R8+R9 together averaged ~0.68 s/question
on QASPER (run log: 50 questions per ~34 s, batch-1 reranking
three pools of 25); per-rung latency was not separately recorded
in the sealed summary because the aggregation rerun used cached
progress. Multi-query generation: 1,437 questions, 3 variants
each, local qwen3:8b, texts local only.

## Reading

Architecture levers as specified do not raise quality on this
set: routing by max chunk similarity is the binding failure
(38.8% recall), and neither smaller aligned chunks nor
multi-query recovers it. Combined with A2 (HY7-HY9 refuted),
the measured gains in this project remain hybrid search (HY1/
HY1b confirmed) and sentence-aligned chunking at 150w (HY3b
confirmed on QASPER). Refuted stays refuted; no rung was
selected or dropped based on results.

Traces: `evaluation/results/traces_R{7,8,9}_{qasper,hold}.jsonl`
(ids/scores/flags/routed papers only, no QASPER text), hashes in
`reports/A3-summary.json` and `reports/ledger.jsonl`. Runner:
`scripts/run_a3_architecture.py`.
