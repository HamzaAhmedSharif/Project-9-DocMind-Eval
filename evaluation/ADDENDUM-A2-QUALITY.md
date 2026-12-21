# Addendum A2 — Quality ladder: stronger components (2026-12-21)

Approved by Hamza 2026-12-21. Committed before any A2 result
exists. Motivation, stated plainly: S1 strengthened the evidence,
not the system; absolute bearing on QASPER at R3 is 0.216. A2
measures how far stronger free local components actually climb,
under the same discipline. HOLD HY1-HY6, A1 HY1b/HY3b/HY4b,
floors, scorer, and sealed traces are unchanged.

## Rungs (one variable per rung, on top of R3)

- R3 (sealed): MiniLM embedder + MiniLM reranker + hybrid BM25/RRF
  + sentence-aligned chunks, top_k=10.
- R4: embedder swap only — BAAI/bge-small-en-v1.5 (free, local).
  Chunk texts, BM25, reranker, pools unchanged.
- R5: reranker swap only — BAAI/bge-reranker-base (free, local,
  batch size 1). Everything else as R4.
- R6: query rewriting only — HyDE: local qwen3:8b (think off,
  temperature 0, seed 20261211) writes a hypothetical answer
  passage per question; retrieval query = question + passage for
  dense and BM25; reranker still scores the original question.
  Everything else as R5.

If a named model cannot be obtained/run locally at zero cost, the
run stops and reports; no silent substitution.

## Sets and metrics

QASPER test set exactly as A1 (414 papers, 1,353 questions, 3,937
facts) primary; HOLD (85 facts) secondary, same definitions.
Bearing recall@10 primary; presence/Gap_ret reported with the A1
structural caveat. Unit question, paper-cluster bootstrap 10,000,
seed 20261211. Latency per question and index size reported per
rung (quality is not free; cost is part of the result).

## Hypotheses (floor 0.03, three-valued, as before)

- HY7: R4 vs R3 bearing gain >= 0.03 on QASPER.
- HY8: R5 vs R4 bearing gain >= 0.03 on QASPER.
- HY9: R6 vs R5 bearing gain >= 0.03 on QASPER.
HOLD deltas descriptive (n=85 cannot resolve 0.03; stated, not
verdicted). No rung is selected/dropped based on results; all
three run and report regardless of outcome.

## Sealing

Traces (ids/scores/flags only, no QASPER text), summary JSON,
report, ledger append, FACTS/README updated only with sealed
numbers. Models downloaded from official Hugging Face repos;
names/revisions recorded in the report.
