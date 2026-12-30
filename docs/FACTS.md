# FACTS — single source of truth

Every number quoted anywhere in this repo traces to a row here.
scripts/check_claims.py enforces the allowed/forbidden lists.

## Frozen inputs (E0, 2026-12-03)

| Item | Value | Source |
|---|---|---|
| HOLD questions | 96 (84 answerable, 12 unanswerable; 4 x 24 papers) | evaluation/frozen/holdout_questions.jsonl |
| HOLD SHA-256 | 43B7637E2841B81EEF50E8745B7275F2ABEADAEC5AF975C3423E631A5BE6A8B3 | PROVENANCE.json |
| Manifest papers | 24 (post-cutoff, fixed procedure) | evaluation/frozen/heldout_manifest.json |
| Manifest SHA-256 | 909253FE35904AA6AAEF2057F08D3B4B045C6FE1C7A9D4B19D0492D230E0B9B0 | PROVENANCE.json |
| Transformer control | 12 doc questions, 26 key facts | evaluation/frozen/p7_questions.py |

## Inherited baseline (Project 7 results — credited to P7, never re-claimed)

| Item | Value | Source |
|---|---|---|
| P7.3 S1 (A4 / B4) | 23/26, 24/26 | P7 docs/FACTS.md (b0d1f0f) |
| P7.3 retrieval ceiling C' | 26/26 | P7 docs/FACTS.md |
| P7.2 frozen ceiling C | 23/26 | P7 docs/FACTS.md |
| P7 S2 absent (corrected rule) | 3/4 (erratum pending Hamza approval) | P6-P7 erratum drafts, 2026-12-01 |

## P9 results (sealed 2026-12-18; 85 facts, 84 answerable questions)

| Rung | Presence | Bearing | Gap_ret | FT answered |
|---|---|---|---|---|
| R0 dense | 71/85 | 53/85 | 0.212 | 58/85 |
| R1 +rerank (P7 baseline) | 76/85 | 62/85 | 0.165 | 58/85 |
| R2 +hybrid BM25/RRF | 82/85 | 71/85 | 0.129 | 63/85 |
| R3 +sentence-aligned chunks | 82/85 | 77/85 | 0.059 | 63/85 |

Sources: reports/E2-hold-baselines.md, E3-r2-hybrid.md,
E4-r3-chunking.md, E5-answerability.md; traces and generations in
evaluation/results/; ledger reports/ledger.jsonl.

Hypotheses (pre-registered, evaluation/PREREG.md):
HY1 hybrid bearing +0.106 [0.051, 0.157] CONFIRMED.
HY2 closed-book control 5/26 vs HOLD 1/85, diff 0.181
[0.030, 0.335] CONFIRMED.
HY3 chunking bearing +0.071 [0.000, 0.148] INCONCLUSIVE.
HY4 Gap_ret at R1 0.165 [0.072, 0.265] CONFIRMED.
HY5 pooled diff 0.170 [-0.058, 0.427] INCONCLUSIVE.
HY6 not run: E6 trigger did not fire (7 questions < 8).

Generators on identical contexts: base llama3.2:3b answered
66/85 (R1), 69/85 (R3); fine-tuned 58/85, 63/85. FT abstention
on absent HOLD questions 11/12 at every rung, control 4/4;
base 4/12 (R1), 5/12 (R3), control 3/4 (A7 correction
2026-12-24, P8 primary rule; superseded banned-matcher values
FT 1/12, base 9/11 in ERRATA.md). A4.5 absent abstention
corrected: FT 11/12, base 9/12, qwen 9/12.
Exploratory post-hoc qwen3:8b arm: 66/85 (R1), 72/85 (R3) —
labelled exploratory, never a verdict
(reports/E5-qwen-exploratory.md).
RAGAS capped sample dropped as unreliable by pre-registered rule
(min binarized kappa 0.282 < 0.80; reports/E5-ragas-addendum.md).


## QASPER replication (S1-S3, Addendum A1; sealed 2026-12-21)

Public benchmark caveat: embedding/reranker may have seen the
source corpus; retrieval-only. 414 papers, 1,353 questions,
3,937 highlighted-evidence facts; global retrieval, same ladder.
Question-unit presence = bearing at every rung (A1 presence
definition collapses to bearing; see report), Gap_ret 0.000.
Bearing: R0 0.106, R1 0.131, R2 0.172, R3 0.216.
HY1b CONFIRMED (+0.041 [0.030, 0.053]).
HY3b CONFIRMED (+0.044 [0.032, 0.056]); HOLD HY3 inconclusive,
both stated per combination rule.
HY4b REFUTED at floor (Gap_ret 0.000, structural; HOLD HY4
unchanged). Cut rate QASPER R0 0.163 -> R3 0.072; HOLD
0.082 -> 0.000. Source: reports/S1-qasper-replication.md,
reports/S1-qasper-summary.json.

## A2 quality ladder (Addendum A2; sealed 2026-12-21)

R4 bge-small embedder, R5 bge-reranker-base, R6 HyDE qwen3:8b,
one variable per rung on R3. QASPER bearing@10: R3 0.216,
R4 0.222, R5 0.210, R6 0.179.
HY7 REFUTED at floor (+0.006 [-0.002, 0.015]).
HY8 REFUTED at floor (-0.012 [-0.022, -0.002]).
HY9 REFUTED at floor (-0.031 [-0.046, -0.016]).
HOLD descriptive bearing: R4 78/85, R5 81/85, R6 76/85
(R3 sealed 77/85). Source: reports/A2-quality-ladder.md,
reports/A2-summary.json.

## A3 architecture ladder (Addendum A3; sealed 2026-12-21)

R7 paper routing, R8 aligned 100w chunks, R9 multi-query
qwen3:8b, on R3 base. QASPER bearing@10: R3 0.216, R7 0.195,
R8 0.175, R9 0.167.
HY10 REFUTED at floor (-0.021 [-0.032, -0.010]).
HY11 REFUTED at floor (-0.020 [-0.032, -0.009]).
HY12 REFUTED at floor (-0.008 [-0.016, -0.000]).
Routing recall QASPER R7 0.388, R8 0.407; HOLD 1.000 / 0.976.
HOLD descriptive bearing: R7 78/85, R8 78/85, R9 77/85
(R3 sealed 77/85). Source: reports/A3-architecture-ladder.md,
reports/A3-summary.json.

## A4.1 headroom (Addendum A4; sealed 2026-12-24)

Oracle@10 greedy coverability bound QASPER R3 0.8484; the
stack's own candidate pool@100 = 0.345, so the oracle is a
coverability bound, not a target or headroom. Hit@10 R3
QASPER 0.3082, HOLD 0.9048; oracle HOLD 1.0000 with
pool@100 = 0.345 sentence required beside oracle mentions
per claims rule. Two pool constructions, both reported,
neither selected post hoc: sealed pool (dense and BM25
depth 25, then fused; QASPER R3 pool@25 0.2405, HOLD
0.9765) and deep-fused pool (depth 100, then top 25;
QASPER R3 0.2428, HOLD 0.9529). Headline uses sealed pool.
R10 trigger capped by diagnostics: no run (pool gain
0.1019 passes, reranker loss 0.0478 fails 0.06).
Source: reports/A4-1-headroom.md, reports/A4-1-summary.json.

## A4.2/A4.3/A4.5 + A5 (sealed 2026-12-24)

A4.2/A6.3 specificity corrected (A4.2 question-unit bearing was hit@10): S=0 n=1163 R3 hit@10 0.2580 question-unit bearing 0.1754; S=1-2 n=186 hit@10 0.6183 question-unit bearing 0.4652. HY4c reachable-only CONFIRMED gap 0.0791 CI [0.0605, 0.0988] PNB 70 (fragment 32, spurious 38); R3 gap 0.0633 (fragment 13, spurious 43); original superseded. Offset audit chunks 100/100;
evidence 47/50 exactly once, 3 absent (disclosed).
A4.5 HOLD oracle ceiling (may be easier than real use;
pool@100 = 0.345 beside oracle mentions per claims rule):
FT 73/85, base 77/85, qwen3:8b 80/85; determinism 20/20.
A5 scale curve descriptive: R3 question-unit bearing N=1 0.6868,
4 0.5524, 16 0.4241, 24 0.3864, 64 0.3241, 207 0.2536,
414 0.2159; R0 0.5652 to 0.1060. Non-increasing in N.
Sources: reports/A4-2-3-specificity-hy4c.md,
reports/A4-5-hold-oracle.md, reports/A5-scale-curve.md, reports/A6-corrections.md
and matching summary JSONs.

## A9 (2026-12-25)

A9.1 noise audit n=200: answered-flag flips 0.0 rerun vs
rerun and vs sealed; text-identical 0.995 reruns, 0.95 vs
sealed; sample bearing-PNB 0.0333
unchanged. No noise caveat required. A9.3 determinism gate
14/20 (twice) FAILED >=95%; A4.6 stopped at gate, not run.
Source: reports/A9-noise-gate.md, A9-1-noise-summary.json.

## A4.6 per-paper calibration (Addendum A4/A10.5; sealed 2026-12-26)

Gate replaced after failure: A9.3 determinism gate 14/20
twice, A10 probes 11/20 and 10/20 (bar 19/20). Two full
runs per arm, separate run caches; an arm is reported only
if Answer F1 differs by <=0.5 points. All three arms are
reported. Setting: per-paper gold-paper retrieval, R3
pipeline top-10 chunks (not full paper), all 1,451 QASPER
test questions, mapped answers, official QASPER evaluator
run locally (code not vendored). Secondary, never combined
with global results; not a leaderboard claim (the standard
QASPER setting gives the full paper). Base primary;
qwen3:8b and FT exploratory.

- base: Answer F1 run1 26.87, run2 26.90, diff 0.026pts
  REPORTED (20/1451 answers differed between runs).
- qwen3:8b (exploratory): 35.97 / 35.97, diff 0.000pts
  REPORTED (0/1451 answers differed).
- FT (exploratory): 44.56 / 44.56, diff 0.000pts REPORTED
  (0/1451 answers differed).
- Answer F1 by type (run1, mapped): base extractive
  0.2573, abstractive 0.1794, boolean 0.5254, none 0.1481;
  qwen3:8b 0.3533 / 0.2253 / 0.4956 / 0.5537; FT 0.4042 /
  0.2467 / 0.6857 / 0.7586.
- Evidence F1 0.0021 in every arm and run (sealed JSON
  only, not in README/note tables). Official Evidence F1 is not interpretable here: the evaluator matches whole evidence paragraphs as exact strings, while our retrieval unit is a chunk of about 150 words. Evidence retrieval is measured by the bearing metrics.
  Wiring proof (A11): gold evidence fed as predictions
  scores Evidence F1 0.9998, so the artifact is the
  string match, not the evaluator wiring. Evaluator file
  SHA-256 781aba7cd8e524bef4f0a1b4bf3504e5b02cb1d8d5bf32a8f
  0a89dfa83e86bfe, identical to the tarball member; the
  crash fix was our call site only
  (get_answers_and_evidence(data, False)).
- Missing predictions 0 in every arm and run.

Source: reports/A4-6-summary.json, reports/A4-6-perpaper.md,
reports/A4-6-summary-run1.json, reports/A4-6-summary-run2.json,
evaluation/results/generations_a4_6_run1.jsonl,
evaluation/results/generations_a4_6_run2.jsonl.


## A11 last analysis (descriptive, recompute-only)

Run1 overall precision/recall/F1: base 0.217/0.623/0.269
(mean answer 76.1 words), qwen3:8b 0.303/0.626/0.360
(45.3 words), FT 0.406/0.603/0.446 (19.5 words).
Span-token recall >=0.8 on extractive questions (n=960):
base 0.605, qwen3:8b 0.576, FT 0.447. Run2 matches to
0.001 except base span rate 0.607. By-type P/R/F1 in
reports/A11-last-analysis.md. Experiments frozen after
A11; Groq arm cancelled.

## Forbidden claims (claims check enforces)

- Any P9 improvement number before a sealed run exists.
- Reranking as a P9 contribution (it is P7's).
- The old "4/4 abstention" lines for P6/P7 (superseded; corrected
  values above).
- The 61.5%->92.3% recall figure without its post-hoc-tuning
  caveat (tuned on the same 12 evaluation questions).
- Oracle described as 85% headroom; any oracle mention without pool@100 = 0.345 in same paragraph.
- Beats/outperforms published or leaderboard; FT is the best model; P8 confirmed; contamination-free (say post-cutoff). (A11 bans, enforced in check_claims.py.)

A4.7 blind classification completed 2026-12-31: exact agreement
4/25, kappa 0.028; non-identical label sets, no post-hoc mapping,
does not validate loss categories
(reports/A4-7-blind-classification.md).

A12 fresh blind classification: agreement 9/25, kappa 0.161;
supplementary, A4.7 unchanged, categories not human-validated
(reports/A12-fresh-blind-classification.md).

Release v1.0.0-rc published 2026-12-31, Zenodo DOI 10.5281/zenodo.25809798, archive zip 9,510,005 bytes verified live.
