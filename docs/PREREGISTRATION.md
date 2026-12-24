> RETIRED DRAFT (2026-12-24, P0 gate 7): this draft never
> locked and contradicts the locked protocol in places
> (HY2 definition, num_ctx, R2 sparse stage). The binding
> pre-registration is evaluation/PREREG.md plus addenda
> A1-A7 in evaluation/. Kept for history only; do not cite.

# P9 Pre-registration (DRAFT — locks before the first run)

Status: DRAFT. Binds when Hamza confirms the lock and this file's
status line flips in the same commit. After locking: changes only
by append-only DECISIONS entries with daggers; original runs stay
in every table; refuted stays refuted.

## Frozen inputs (hash-locked, see evaluation/frozen/PROVENANCE.json)

- HOLD: 96 questions (84 answerable, 12 unanswerable; 4 x 24
  papers), SHA-256 43B7637E...A8B3 (full hash in PROVENANCE.json).
- Manifest: 24 post-cutoff papers, SHA-256 909253FE...9B0.
- Transformer control: P6 questions + scorer (P7 frozen copies).
- Dense stage: all-MiniLM-L6-v2 (fastembed ONNX), unit-norm
  checked, never swapped mid-ladder.
- Reranker: Xenova/ms-marco-MiniLM-L-6-v2 quantized ONNX (P7.3
  component, credited to P7), FIXED batching (one full candidate
  batch per call; batching-invariance test in CI).
- Baseline chunking: global word-stream, 150 words / overlap 25
  (P6/P7 parity), first-word page attribution.

## Ladder (fixed top_k = 10; one variable per rung)

- R0 dense-only. R1 = R0 + rerank (dense top-25 -> top-10; the
  P7.3 system = baseline). R2 = R1 + hybrid fusion (sparse list
  via Postgres tsvector ts_rank_cd on the ready tsv column, or
  local rank_bm25 — E3 timing probe decides, recorded in
  DECISIONS; fused by RRF k=60, then reranked as R1). R3 = R2 +
  one chunking variant (locked at E0). R4 optional query
  rewriting, only if R2/R3 leave a measured vocabulary-mismatch
  loss; skipping R4 with a measured reason is valid.

## Metrics (frozen scorer; ceilings recomputed per rung)

- Retrieval: bearing-chunk recall@10, regex-present key-fact
  coverage, per-rung ceiling.
- Answerability (E5): key-fact answer rate under the frozen
  generator; presence-vs-answerability gap; absent-question
  abstention under the CORRECTED primary rule from P8 (the
  vendored phrase-matcher is banned).
- Uncertainty: paired cluster bootstrap (cluster = paper, 10,000
  resamples, seed fixed at lock) for every delta and gap.
- Secondary: RAGAS faithfulness + context metrics on a capped
  sample (size + zero-cost judge route locked at E0), reported as
  agreement with the primary scorer, never as headline.
- Every run emits committed JSON traces.

## Hypotheses and gates

- HY1: R2 recall@10 > R1 on HOLD; paired cluster-bootstrap 95%
  CI excludes 0. Refuted if CI includes 0 or delta negative.
- HY2: presence-vs-answerability gap on HOLD > gap on the
  Transformer control (same generator, rung R1); CI excludes 0.
- HY3: R3 vs R2 delta meets a margin locked at E0 from R1/R2
  variance, written here before R3 runs.
- E2 sanity gate: R1 on the Transformer control reproduces
  ceiling C' = 26, or E3 waits until the discrepancy is explained
  in DECISIONS.
- E1 gate: recall@10 computable for all 84 answerable items;
  extraction failures logged, never silently dropped.
- Budget gate: zero paid API calls.

## Generator (E5; ruling at lock)

Proposed: docmind-ft q8_0 via Ollama (temperature 0, num_ctx
4096, the evaluated P8 configuration) primary; llama3.2:3b base
control arm if runtime allows. HY2 is within-generator, so P8's
result is not re-claimed.

## Do-not-touch

P6/P7/P8 repos' results, gates, sealed outputs (the erratum is a
separate Hamza-approved docs change); HOLD/manifest contents;
the frozen scorer's accept-patterns; P7.3's credited numbers.
