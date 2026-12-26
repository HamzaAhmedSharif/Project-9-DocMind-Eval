# P10 backlog (kept out of P9 by design)

- Hybrid productionization: GIN index on the P7 `tsv` column,
  RRF fusion in the service, measured against P9's R2 result.
- Sentence-aligned ingestion if HY3 confirms.
- Batch-1 reranking note for the service path.
- Observability: LangSmith/tracing trigger (plan section 2.5) —
  live traffic exists in P10, not in P9's offline evaluation.
- Generator-side carry-overs (out of P9, plan D0b): official
  QASPER protocol, multi-seed training, retrain without the
  2560-token cutoff (a future P8.1).

- Chunking-audit CLI (S6): moved to P10 backlog 2026-12-26 (Claude/Hamza); code frozen for P9 release, adding a tool would reopen review. Existing `chunking/` code remains as sealed.
