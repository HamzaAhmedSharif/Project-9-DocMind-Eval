# Addendum A5 — Corpus-scale curve (2026-12-24)

Approved Hamza 2026-12-24 Class C, committed before any A5
result. Descriptive, no verdict, no selection.
Partition A1-kept QASPER papers into disjoint blocks size N,
seeded random order seed 20261211; each question evaluated
only against chunks of its own block (gold paper always
inside). Grid N {1,4,16,24,64,207,414}; block sizes differ
<=1; N=414 sealed global; N=1 per-paper.
Rungs R0 and R3 only; pipeline batch-1 rerank top_k10 floors
unchanged. Metrics question-unit + fact-level bearing, hit@10,
MRR, paper-cluster bootstrap 10000 seed20261211; R3-R0 each N.
Prediction stated: bearing non-increasing in N both rungs.
HOLD 24-paper global plotted separate point (question style
differs). N=1 retrieval half of A4.6, shared computation,
labels separate; A4.6 answer F1 stays standard setting.
Claims rules (Claude 2026-12-24): ban 85% headroom oracle
reading; pool@100=0.345 sentence next to any oracle mention;
both pool constructions in FACTS.
