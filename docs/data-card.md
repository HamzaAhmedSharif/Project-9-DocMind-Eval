# Data card — Project 9 evaluation sets

## Sets

### HOLD (primary, post-cutoff)

- 24 papers published after the generator's knowledge cutoff,
  selected by a fixed procedure and frozen in
  `evaluation/frozen/heldout_manifest.json`
  (SHA-256 `909253FE35904AA6AAEF2057F08D3B4B045C6FE1C7A9D4B19D0492D230E0B9B0`).
- 96 questions: 84 answerable (85 key facts) and 12 unanswerable,
  4 per paper, frozen in `evaluation/frozen/holdout_questions.jsonl`
  (SHA-256 `43B7637E2841B81EEF50E8745B7275F2ABEADAEC5AF975C3423E631A5BE6A8B3`).
- Evidence sentences annotated from paper text; presence uses
  frozen accept patterns, bearing requires the whole evidence
  sentence inside one retrieved chunk.
- Papers are fetched from arXiv by the manifest and are never
  committed or redistributed here. Licences: 14 CC BY 4.0,
  10 arXiv non-exclusive. CC BY evidence rows (50) are retained
  with attribution in `docs/ATTRIBUTION.md`; non-CC-BY evidence
  rows (35) carry SHA-256 hashes instead of text (see `NOTICE`;
  earlier commits were not rewritten).

### QASPER (replication at scale, public benchmark)

- QASPER v0.3 test split, answerable questions with text and
  highlighted evidence: 414 papers kept, 1,353 questions,
  3,937 deduplicated highlighted-evidence facts. Retrieval is
  global across all 414 papers, matching the HOLD scoping.
- HY4c/HY5c subset: 892 questions with at least one qualifying
  extractive span (at least 2 content tokens, inside highlighted
  evidence), 2,361 qualifying spans; reachable subset 885
  questions after the A6.1 census (7 questions unreachable
  because their evidence is absent from the assembled paper text,
  overwhelmingly float/table/figure selections).
- QASPER data is not redistributed; committed traces carry IDs,
  scores, and flags only. Caveat stated wherever QASPER numbers
  appear: it is a public benchmark and the embedding/reranker
  models may have been exposed to its source corpus.

### Transformer control (contaminated control)

- 12 document questions, 26 key facts, plus absent questions,
  frozen from the earlier DocMind projects
  (`evaluation/frozen/p7_questions.py`, `p7_scoring.py`).
- Purpose is contrast: closed-book coverage is 5/26 on the
  control against 1/85 on HOLD (HY2 confirmed), which is the
  contamination effect made measurable. Control numbers are
  credited to the earlier projects and never re-claimed as P9
  results.

## Intended use

- Measuring retrieval quality (presence, bearing, gap) and
  answerability under a fixed top_k = 10, one variable per rung,
  with paper-cluster bootstrap confidence intervals
  (10,000 resamples, seed 20261211).
- Comparing chunking and fusion schemes on identical contexts.

## Out of scope

- Training or fine-tuning any model on HOLD or QASPER test data.
  The fine-tuned generator was trained in Project 8, before and
  independently of these sets; it is excluded from the QASPER
  generation arm (HY5c) for exactly this reason.
- Leaderboard comparison: the A4.6 setting (local 3B, top-10
  chunks from the gold paper) is not the standard QASPER setting
  and must not be presented as one.
- Generalisation beyond the measured corpora: HOLD is 24
  computer-science paper clusters; effects below roughly 0.11
  read as inconclusive there, not absent.

## Known limitations and biases

- HOLD question style differs from QASPER; the two sets are
  reported side by side, never pooled into one headline.
- On QASPER the original presence definition collapses to
  bearing (HY4b refuted at floor, definitional); the powered gap
  measurement is HY4c on the qualifying-span subset, gap 0.0791
  at R1 with fragment 32 and spurious 38, and 0.0633 at R3 with
  fragment 13 and spurious 43.
- 337 of 3,937 QASPER evidence sentences are absent from the
  assembled paper text (323 float/table/figure markers); absent
  evidence cannot be bearing or fragment and is counted, not
  dropped silently (A6.1 census).
- Human blind gap classification (A12, 25 cases) was completed
  2026-12-31: exact-label agreement 20/25, kappa 0.738. the
  loss categories are not human-validated, remain descriptive only, and no headline result depends on them. The loss categories are not human-validated and remain
  descriptive (reports/A12-blind-classification.md).
- A capped RAGAS sample was dropped as unreliable by the
  pre-registered rule (judge self-agreement kappa 0.282 below
  the 0.80 threshold); no judge-based quality claim is made.

## Reproducibility

Frozen inputs are hash-locked (`evaluation/frozen/PROVENANCE.json`);
sealed traces and generations are in `evaluation/results/`; run
reports in `reports/`; the run ledger is `reports/ledger.jsonl`.
Every quoted number traces to `docs/FACTS.md`.

## A4.6/A11 note

A4.6 uses all 1,451 QASPER test questions per-paper; A11 is a descriptive recompute on sealed A4.6 outputs. Experiments frozen after A11.
