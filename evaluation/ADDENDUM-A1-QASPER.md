# Addendum A1 — QASPER retrieval replication (2026-12-21)

Approved by Hamza 2026-12-21 (Claude Strength Pack S1–S3 + A1).
Committed before any QASPER retrieval result exists. This addendum
does not change HOLD, HY1–HY6 on HOLD, floors, rungs, scorer, or
ledger rules; it adds a second, larger retrieval-only set.

## Set

QASPER v0.3 test split, all answerable questions with text evidence
and highlighted evidence sentences. No subsampling. Dev split only
for debugging code, never for choosing parameters. Exact paper /
question / fact counts are recorded from the loaded file at build
time, before any retrieval run, in the S1 report.

## Role and caveats

Retrieval-only confirmatory replication. Presence, bearing, and
recall do not depend on whether a generator has seen the papers, so
generator contamination is irrelevant to these metrics. Caveats
stated wherever QASPER numbers appear: public benchmark; the
embedding/reranker models may have been exposed to the source
corpus; QASPER evidence is human-highlighted sentences, matching
the bearing definition; wording is "post-cutoff" for HOLD, never
"contamination-free" anywhere.

## Definitions (same as HOLD)

- Ladder R0 dense → R1 +rerank (Project 7 baseline) → R2 +hybrid
  BM25/RRF → R3 sentence-aligned chunking; fixed top_k=10; one
  variable per rung; same embedder, reranker (batch size 1), BM25
  parameters, RRF k=60, chunking parameters as the sealed HOLD runs.
- Presence: evidence text present in the concatenated top-10
  context (normalized containment). Bearing: a highlighted evidence
  sentence whole inside one retrieved chunk. Gap_ret = presence −
  bearing.
- Unit: question, clustered by paper; paired paper-cluster
  bootstrap, 10,000 resamples, seed 20261211. Three-valued outcomes
  with the same floors as HOLD.

## Hypotheses

- HY1b: R2 vs R1 bearing recall@10 gain ≥ 0.03.
- HY3b: R3 vs R2 bearing gain ≥ 0.03, with the presence
  side-constraint (presence must not drop).
- HY4b: Gap_ret at R1 ≥ 0.05 with CI lower bound > 0.

## Combination rule

A rung effect is claimed only if QASPER is CONFIRMED and HOLD is
not REFUTED. If HOLD is inconclusive and QASPER is confirmed, the
report states both outcomes. If the sets disagree in direction,
the report says "inconsistent across sets". QASPER never rescues a
refuted HOLD hypothesis and never rewrites a HOLD verdict.

## Secondary, descriptive only (S2/S3)

Cut rate (share of evidence sentences split by a chunk boundary,
R0 vs R3, on HOLD and QASPER; chunk-size sweep 100/150/200/250
words exploratory), recall@25 pool before reranking, reranker
loss, bearing-chunk rank/MRR. Labelled secondary/exploratory;
cannot rescue HY1/HY1b.

## Sealing

Traces committed as JSON with hashes in the ledger, same as HOLD.
QASPER source data itself is not redistributed in this repo; the
loader and build script are, with the download source named.
