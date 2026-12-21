# Addendum A3 — Architecture ladder (2026-12-21)

Approved by Hamza 2026-12-21. Committed before any A3 result
exists. A2 showed stronger components do not raise quality
(HY7-HY9 refuted). A3 tests architecture levers, one variable per
rung, on top of the best sealed configuration. Best sealed =
R4 (bge-small embedder, bearing 0.222 QASPER) is NOT selected as
base by results; base is R3 sealed configuration to keep the
ladder interpretable, with R4 reported alongside. Actually:
base = R3 (MiniLM embedder/reranker, hybrid, aligned 150w).
Prior verdicts unchanged.

## Rungs

- R7 paper routing: score papers by max dense chunk similarity
  (MiniLM, R3 chunks); keep top-10 papers; hybrid pool + rerank
  restricted to chunks of those papers; top_k=10. Routing recall
  (gold paper in top-10) reported.
- R8 smaller aligned chunks: sentence-aligned target 100 words
  (whole-sentence overlap >=25, hard max 250), on top of R7;
  everything else unchanged. Chunk count reported.
- R9 multi-query: local qwen3:8b (think off, temp 0, seed
  20261211) generates 3 question rephrasings; dense+BM25 pools
  per variant fused by RRF k=60; reranker scores original
  question; on top of R8.

## Sets, metrics, hypotheses

QASPER A1 set primary (414/1,353/3,937), HOLD descriptive.
Bearing@10 primary; presence/Gap_ret with A1 caveat; latency per
question reported. Paper-cluster bootstrap 10,000, seed 20261211.
- HY10: R7 vs R3 bearing gain >= 0.03 QASPER.
- HY11: R8 vs R7 bearing gain >= 0.03 QASPER.
- HY12: R9 vs R8 bearing gain >= 0.03 QASPER.
Three-valued, floor 0.03. All rungs run regardless.

## Sealing

Traces ids/scores/flags only, summary, report, ledger, FACTS/
README sealed numbers only, claims/ruff/pytest, push, CI verify.
Multi-query texts kept local, hash in summary.
