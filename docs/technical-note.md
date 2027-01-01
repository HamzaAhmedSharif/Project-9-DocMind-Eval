# Where RAG Loses the Answer

### Presence, bearing, and answerability in a measured retrieval ladder

Hamza Ahmed Sharif — Project 9 (DocMind evaluation chapter)

> Status: final release v1.0.0. All experiments sealed and frozen
> after Addendum A11 (2026-12-26); Groq arm cancelled. Title by
> the pre-registered A8.3 rule (HY5c inconclusive).

## Abstract

Retrieval can return the answer text without returning it
in a usable form. We separate presence (answer text in the
top-10) from bearing (whole evidence sentence inside one
chunk) on 24 post-cutoff papers (85 facts) and replicate
at QASPER scale (414 papers). HOLD bearing rises 62/85 to
77/85 under hybrid search and sentence-aligned chunking
(reranking 53/85 to 62/85 is Project 7.3's result) while
fine-tuned answered rises 58/85 to 63/85. Hybrid fusion (+0.041) and sentence-aligned
chunking (+0.044) are confirmed on QASPER; six stronger or
architectural alternatives were refuted at their floors.
The presence-bearing gap is confirmed twice at 6-8 points
(HY4c 0.0791 at R1, fragment 32, spurious 38), but its
answerability cost is modest and not established (HY5c
0.0815 against a 0.15 floor, inconclusive). Corpus scope
dominates absolute levels (bearing 0.6868 at N=1 paper to
0.2159 at N=414). The fine-tune abstains 11/12 against
base 5/12 and answers less. A corrected scorer bug (A7)
reversed the originally published abstention story.
Inconclusive and refuted results carry the same prominence
as confirmed ones.

## 1. Introduction

- The failure this note isolates: retrieval can return the answer
  text without returning it in a form a generator can use.
  Presence (answer text somewhere in the top-10) overstates
  usable evidence; bearing (whole evidence sentence inside one
  chunk) is the stricter, generator-facing quantity.
- Contributions: (i) a pre-registered ladder separating the two
  quantities on post-cutoff papers; (ii) a powered replication at
  QASPER scale with a fragment/spurious decomposition of the
  gap; (iii) a corpus-scale curve showing how much of the low
  global level is scale, not scheme; (iv) a per-paper calibration (A4.6)
  under the same pipeline.
- What this note does not claim: no generator improvement, no
  leaderboard standing, no generalisation beyond the measured
  corpora (see Limitations).

## 2. Method

- Sets: HOLD (24 post-cutoff papers, 85 facts, 12 absent
  questions), QASPER test (414 papers, 1,353 questions, global
  retrieval), Transformer control for the contamination contrast.
  Full detail in `docs/data-card.md`.
- Ladder: R0 dense, R1 + rerank (Project 7 baseline, credited
  there), R2 + hybrid BM25/RRF, R3 + sentence-aligned chunks;
  fixed top_k = 10, one variable per rung, no tuning on the
  held-out set. Components and decoding in `docs/model-card.md`.
- Metrics: presence, bearing, Gap_ret = presence - bearing,
  answered under the frozen scorer; paper-cluster bootstrap,
  10,000 resamples, seed 20261211; three-valued verdicts against
  pre-registered floors. Registration trail:
  `docs/preregistration-trail.md`.
- Present-not-bearing decomposition: fragment (span in a chunk
  overlapping the evidence sentence) against spurious (span
  present elsewhere). Every gap statement in this note carries
  its fragment/spurious split.

## 3. Results

### 3.1 The ladder on HOLD

| Rung | Presence | Bearing | Gap_ret | Answered (FT) | Answered (base) |
|---|---|---|---|---|---|
| R0 dense | 71/85 | 53/85 | 0.212 | 58/85 | — |
| R1 +rerank | 76/85 | 62/85 | 0.165 | 58/85 | 66/85 |
| R2 +hybrid | 82/85 | 71/85 | 0.129 | 63/85 | — |
| R3 +aligned | 82/85 | 77/85 | 0.059 | 63/85 | 69/85 |

HY1 (hybrid) and HY4 (gap at R1) confirmed; HY3 (aligned
chunking) inconclusive on HOLD (+0.071, CI [0.000, 0.148]);
HY2 contamination contrast confirmed (closed-book 5/26 control
against 1/85 HOLD); HY5 inconclusive; HY6 trigger did not fire.
Figure 1 (`docs/figure-funnel.svg`).

### 3.2 Replication at QASPER scale

Bearing 0.106 (R0) to 0.131 (R1) to 0.172 (R2) to 0.216 (R3);
HY1b +0.041 [0.030, 0.053] and HY3b +0.044 [0.032, 0.056]
confirmed. HY4b refuted at floor for a definitional reason
(presence collapses to bearing under the original definition);
the definition was applied literally and not revised after
seeing results. Stronger components (A2) and architecture
levers (A3) were refuted at their floors and remain in the
tables.

### 3.3 The powered gap and its taxonomy

HY4c reachable subset (885 questions): gap 0.0791
[0.0605, 0.0988] at R1 with fragment 32 and spurious 38;
0.0633 [0.0472, 0.0803] at R3 with fragment 13 and spurious 43.
HY4c confirmed. Spurious presence dominates at R3 on both sets
(HOLD R3: fragment 0, spurious 5), so boundary-cut sentences are
the minority of the remaining gap. Figure 3
(`docs/figure-taxonomy.svg`), panels A-B.

### 3.4 Does bearing predict answering? (HY5c)

Base arm, pooled R1+R3 pairs: answered bearing 0.637 (265/416),
fragment 0.533 (24/45), spurious 0.568 (46/81), neither 0.033
(40/1228). Bearing minus present-not-bearing 0.0815
[-0.0206, 0.1842] against a 0.15 floor: **HY5c inconclusive**.
The qwen3:8b row (0.627 / 0.489 / 0.506 / 0.026) is exploratory
only. Noise audit: 0 answered-flag flips in 200 regenerated
contexts (A9.1). Figure 3, panel C.

### 3.5 Corpus scale

Descriptive curve (A5/A6.6): R3 question-unit bearing 0.6868 at
N=1 paper falling to 0.2159 at N=414; R0 0.5652 to 0.1060; the
R3 advantage persists at every scale and four-seed means track
the sealed curve (Figure 2, `docs/figure-scale.svg`). Absolute
global levels are largely a scale effect; rung differences are
the result.

### 3.6 Abstention, both sides

Corrected rule (A7): fine-tuned abstains 11/12 on absent HOLD
questions at every rung, base 5/12 at R3 (4/12 at R1); false
abstention on answerable questions 2/84 (fine-tuned, R3) and
0/84 (base, R3). The fine-tune abstains far more and answers
less; superseded values are in `ERRATA.md`.

### 3.7 Per-paper calibration (A4.6, secondary)

Gold-paper retrieval, R3 top-10 chunks (not the full
paper), all 1,451 QASPER test questions, base primary,
qwen3:8b/FT exploratory, official evaluator run locally
(code not vendored; file hash identical to tarball). The
determinism gate failed (14/20 twice; probes 11/20, 10/20
against 19/20), so the pre-registered two-full-runs
fallback was used, labelled gate replaced after failure:
base Answer F1 26.87/26.90, qwen3:8b 35.97/35.97, FT
44.56/44.56, all within the 0.5-point reporting rule. Qwen3:8b by type: 0.3533 / 0.2253 / 0.4956 / 0.5537.
By type (run1): base extractive 0.2573, abstractive
0.1794, boolean 0.5254, none 0.1481; FT 0.4042 / 0.2467 /
0.6857 / 0.7586. FT scoring highest does not make it the
better model: it was fine-tuned on QASPER's training
split, rewarding gold-style short answers (mean 19.5
words against base 76.1, A11), while on HOLD R3 it
answered 63/85 against base 69/85; set, scope and metric
all differ, so the reversal cause cannot be isolated.
Official Evidence F1 is not interpretable here: the evaluator matches whole evidence paragraphs as exact strings, while our retrieval unit is a chunk of about 150 words. Evidence retrieval is measured by the bearing metrics.
Local 3B with top-10 chunks is not the standard
full-paper QASPER setting and is not a leaderboard entry.
N=1 retrieval bearing 0.6868 is the retrieval half of
this setting; labels stay separate.

## 4. Limitations

1. HOLD is 24 paper clusters / 85 facts; effects below roughly
   0.11 read as inconclusive, not absent. QASPER replication
   covers retrieval and the HY5c generation contrast, not the
   fine-tuned arm.
2. Many hypotheses (HY1-HY12 plus addenda), per-hypothesis
   floors/CIs, no family-wise correction.
3. One corpus per set, one embedder, one reranker, 3B-class
   generators; QASPER is public and its source corpus may have
   been seen by the embedding/reranker models.
4. The greedy coverability bound sometimes called oracle@10
   (0.8484 on QASPER R3) is not attainable headroom: the stack's
   own candidate pool@100 = 0.345, and both pool constructions
   are reported in `docs/FACTS.md`.
5. Blind human gap classification (A12, 25 cases) reached 20/25
   exact-label agreement (kappa 0.738); the loss categories are
   not human-validated remain descriptive only, and no headline result depends on them. RAGAS was
   dropped as unreliable
   (kappa 0.282 < 0.80); no judge-based claim is made.
6. Greedy generation through Ollama failed the registered
   determinism gate twice (14/20); see `docs/model-card.md`.

## 5. Reproducibility and licence

Every number traces to `docs/FACTS.md`; reports in `reports/`,
sealed traces in `evaluation/results/`, ledger in
`reports/ledger.jsonl`, figures regenerated by
`scripts/make_figures_p9.py`, chunking schemes auditable with
`python -m chunking audit`. Code is MIT; corpus papers keep
their own licences (14 CC BY 4.0 with attribution, 10 arXiv
non-exclusive, hash-only evidence rows); QASPER data is not
redistributed. See `NOTICE` and `docs/data-card.md`.

## Appendix

- A. Pre-registration trail: `docs/preregistration-trail.md`.
- B. Figure captions and alt text: `docs/figures.md`.
- C. Corrections and superseded values: `ERRATA.md`.
- D. A4.6 evaluator: official QASPER evaluator, SHA-256 781aba7cd8e524bef4f0a1b4bf3504e5b02cb1d8d5bf32a8f0a89dfa83e86bfe identical to the tarball member, run locally, not vendored. Mapping (A9.3, fixed before generating): P8-primary abstention maps to Unanswerable, citation markers stripped, first token yes/no alone, otherwise full text. Unmapped sensitivity Answer F1 run1: base 0.1892, qwen3:8b 0.2520, FT 0.2816.


On QASPER (per-paper setting), answer recall is level across the three models (0.60 to 0.63). The official F1 gap comes from precision, which goes with shorter answers (76, 45 and 20 words for base, qwen3:8b and FT). On span recall the order reverses: base 0.605, qwen3:8b 0.576, FT 0.447. Descriptive; no model is declared best.
