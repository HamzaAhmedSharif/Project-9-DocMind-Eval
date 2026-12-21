# S1–S3 QASPER replication (Addendum A1)

Pre-registered in `evaluation/ADDENDUM-A1-QASPER.md`, committed
(3026b75) before any QASPER retrieval result existed. Approved by
Hamza 2026-12-21. Runner: `scripts/run_s1_qasper.py`. Source data:
QASPER v0.3 test split (official AllenAI release), downloaded to the
laptop only; QASPER source text is not redistributed in this repo —
traces carry chunk ids, scores, and flags only.

Caveats (stated wherever these numbers appear): public benchmark;
the embedding/reranker models may have been exposed to the source
corpus; retrieval-only — generator contamination is irrelevant to
presence/bearing/recall. HOLD remains the post-cutoff set.

## Set (counts recorded before retrieval)

- Papers: 416 total, **414 kept** (≥1 kept question)
- Questions: 1,451 total, **1,353 kept** — all answerable questions
  with ≥1 highlighted evidence sentence; no subsampling
- Facts: **3,937** highlighted evidence items, deduplicated per
  question across annotators by normalized text (first occurrence
  kept, deterministic order)
- Text assembly per paper: title, abstract, then each section name
  followed by its paragraphs, in order
- Chunks: R0/R1/R2 window chunking (150 words, 25 overlap) =
  11,922 chunks; R3 sentence-aligned (target 150, whole-sentence
  overlap ≥25, hard max 250) = 11,905 chunks
- Retrieval scope: **global across all 414 papers**, matching the
  sealed HOLD pipeline exactly (HOLD retrieved over all 24 papers'
  chunks, not per-paper). Same embedder (all-MiniLM-L6-v2), reranker
  (ms-marco-MiniLM-L-6-v2 int8, batch size 1), BM25 (k1=1.5, b=0.75,
  same stopwords), RRF k=60, pools of 25, top_k=10. Ties broken by
  stable chunk-index order (deterministic).
- Unit: question (presence/bearing = mean over its facts), paired
  paper-cluster bootstrap, 10,000 resamples, seed 20261211.
  Fact-level hits reported alongside.

## Results

| Rung | Presence (question-unit) | Bearing | Gap_ret | Fact hits P/B of 3,937 |
|---|---|---|---|---|
| R0 dense | 0.106 [0.092, 0.120] | 0.106 | 0.000 | 403 / 403 |
| R1 +rerank (P7 baseline) | 0.131 [0.115, 0.147] | 0.131 | 0.000 | 481 / 481 |
| R2 +hybrid BM25/RRF | 0.172 [0.154, 0.191] | 0.172 | 0.000 | 610 / 610 |
| R3 +sentence-aligned chunks | 0.216 [0.195, 0.237] | 0.216 | 0.000 | 768 / 768 |

Absolute levels are far below HOLD because retrieval is global over
414 papers (11,922 chunks vs HOLD's 1,459) and QASPER highlighted
evidence items are often long multi-sentence spans that must fit
whole inside one 150-word chunk to count as bearing.

### Presence collapses to bearing under the A1 definition — read this

Presence (whole evidence sentence contained in the concatenated
top-10) equals bearing (whole evidence sentence inside one chunk)
for every fact at every rung, so Gap_ret = 0 exactly. This is
structural: top-10 chunks are concatenated in rank order with
overlapping windows, so a sentence split across chunk boundaries
essentially never re-forms contiguously in the concatenation. On
HOLD, presence used short accept patterns, which is why HOLD
Gap_ret is nonzero. The A1 definition was applied literally as
pre-registered; it was not redefined after seeing results. The
consequence: QASPER as defined cannot replicate HY4's gap, and
HY4b below is a statement about this definition on this set, not
evidence against the HOLD gap.

## Hypotheses (same floors, three-valued rule)

- **HY1b CONFIRMED**: R2−R1 bearing +0.041 [0.030, 0.053], floor
  0.03. HOLD HY1 also CONFIRMED (+0.106) — consistent; hybrid gain
  claimed under the combination rule.
- **HY3b CONFIRMED**: R3−R2 bearing +0.044 [0.032, 0.056], floor
  0.03; presence delta identical (+0.044), side-constraint met.
  HOLD HY3 was INCONCLUSIVE (+0.071 [0.000, 0.148]) — per the
  combination rule both outcomes are stated: inconclusive on HOLD,
  confirmed on QASPER; the chunking effect is claimed on that basis,
  HOLD verdict unchanged.
- **HY4b REFUTED at the pre-registered floor**: Gap_ret at R1 =
  0.000 [0.000, 0.000] < 0.05, for the structural reason above.
  HOLD HY4 remains CONFIRMED on its own definition; the sets
  disagree on the gap as defined, stated plainly. QASPER does not
  rewrite the HOLD verdict.

## S2 cut rate (secondary, descriptive)

Share of evidence items present in the paper text but whole in no
single chunk (denominator excludes items not found in paper text:
337/3,937 QASPER, 0/85 HOLD).

| Set | R0 150w windows | R3 aligned | Sweep 100w / 200w / 250w (exploratory) |
|---|---|---|---|
| QASPER | 586/3,600 = 0.163 | 260/3,600 = 0.072 | 0.239 / 0.128 / 0.102 |
| HOLD | 7/85 = 0.082 | 0/85 = 0.000 | 0.106 / 0.118 / 0.047 |

Sentence-aligned chunking more than halves the QASPER cut rate and
eliminates it on HOLD. The sweep is exploratory, never selecting.

## S3 pool metrics (secondary, descriptive, fact-level)

| Rung | recall@25 pool bearing | top-10 bearing | reranker loss | bearing MRR@10 | mean bearing rank |
|---|---|---|---|---|---|
| R0 | 0.149 | 0.102 | 0.047 | 0.043 | 4.26 |
| R1 | 0.149 | 0.122 | 0.027 | 0.062 | 3.43 |
| R2 | 0.189 | 0.155 | 0.034 | 0.073 | 3.81 |
| R3 | 0.241 | 0.195 | 0.046 | 0.096 | 3.67 |

Hybrid search lifts the candidate pool (0.149 → 0.189) before the
reranker acts; aligned chunking lifts it further (→ 0.241). The
reranker step itself loses 0.027–0.046 of pool bearing at top-10.
Secondary only; cannot rescue any hypothesis.

## Sealing

Traces `evaluation/results/traces_R{0,1,2,3}_qasper.jsonl`
(1,353 rows each; chunk ids, pool ids, scores, per-fact
presence/bearing/pool/rank flags; no QASPER text), SHA-256 in
`reports/ledger.jsonl` and `reports/S1-qasper-summary.json`.
