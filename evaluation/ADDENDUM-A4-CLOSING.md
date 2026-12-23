# Addendum A4 v2 — Closing program (2026-12-23)

Approved by Hamza 2026-12-24 (Class C), with offset-recompute
clause. Committed before any A4 result exists. Claude ruling:
close lever hunt; no new retrieval rungs except conditional R10.
Census (read-only, pre-commit): extractive questions 960,
span-inside-highlighted 956, spans <2 content tokens 634/2995
(21.17%), qualifying subset 892 questions / 2361 spans; chunk
tables store no character offsets.

Principle: all metrics defined now; all reported; none selected.
Unit QASPER extractive: question, clustered by paper. Subset:
A1-kept questions with >=1 extractive span inside a highlighted
evidence sentence; spans <2 content tokens excluded; counts
reported.
Offset clause: chunk tables store no offsets; character offsets
are recomputed deterministically from sealed chunking code and
paper-text assembly, verified by exact text match, before any
A4.3 computation; ambiguous alignments counted and reported.

A4.1 recompute + no-rerank deep retrieval: hit@10, MRR first
bearing chunk, oracle@10 greedy cover (lower bound), fused-pool
bearing recall 25/50/100 (dense+BM25 depth100 fused, no rerank),
reranker loss@25 S3 definition. HOLD pool from sealed
pool_chunk_ids. R10 trigger HY13: QASPER R3 pool@100-pool@25
>=0.06 AND reranker_loss@25 >=0.06 (S3: 0.0455, expected no
fire; formal outcome recorded). If fires: pool100 same reranker
top_k10 floor0.03.
A4.2 strata question text only: S(q)=distinct content tokens in
<=5 papers; S=0,1-2,>=3; bearing descriptive; prediction
non-decreasing.
A4.3 HY4c: presence=qualifying span normalized in concatenated
top-10; bearing=highlighted evidence sentence containing span
whole in one chunk. Decomposition present-not-bearing: fragment
(span in chunk whose recomputed range overlaps evidence
sentence) vs spurious. Verdict Gap_ret R1 >=0.05 CI lower>0;
R3 secondary. Bootstrap 10000 seed20261211 paper-cluster.
A4.4 HY5c: base llama3.2:3b-instruct-q8_0 p7-v3 greedy sealed
R1/R3 contexts. answered=span-token recall>=0.8 >=1 qualifying
span; secondary exact containment + official token F1. Test
P(ans|bearing)-P(ans|present-not-bearing)>=0.15 pooled R1+R3
clustered paper; NOT ASSESSABLE if <30 pnb pairs. Three-way
split bearing/fragment/spurious. qwen3:8b exploratory. FT
excluded (QASPER train).
A4.5 oracle context gold evidence only: HOLD FT/base/qwen;
QASPER subset base/qwen. Generator ceiling.
A4.6 secondary never combined: per-paper gold-paper retrieval
all 1451 test, R3 pipeline top_k10; base primary, qwen+FT
exploratory; official evaluator local answer F1 by type, code
not vendored; disclosure not leaderboard, local 3B top-10 not
full paper.
A4.7 blind classification 25 cases Hamza, kappa.
Title rule: keep Present but Not Answerable only if HY5c
confirmed else Where RAG Loses the Answer.
Unchanged floors/ledger/three-valued/refuted stays refuted.
Sequence: A4.1 report stop Claude review; A4.3+A4.5 HOLD report
stop; A4.4+A4.2 report stop; A4.6 report.
