# Where RAG Loses the Answer

### Presence, bearing, and answerability in a measured retrieval ladder

Hamza Ahmed Sharif — Project 9 (DocMind evaluation chapter)

> Status: skeleton with sealed results filled in. Sections marked
> [A4.6] are placeholders: A4.6 has not run (determinism gate,
> Addenda A9/A10), and no number may be quoted for it until it
> seals. Title by the pre-registered A8.3 rule (HY5c
> inconclusive), not chosen after the fact.

## Abstract

[Draft after A4.6 seals. Required contents: the presence/bearing
distinction; HOLD bearing 53/85 to 77/85 across the ladder with
fine-tuned answered 58/85 to 63/85; QASPER confirmation of hybrid
(+0.041) and aligned chunking (+0.044); the powered gap HY4c
0.0791 at R1 with fragment 32 and spurious 38; HY5c inconclusive
at 0.0815 against a 0.15 floor; the scale curve 0.6868 at N=1 to
0.2159 at N=414; abstention 11/12 fine-tuned against 5/12 base;
[A4.6 one-sentence result]. Inconclusive and refuted results at
the same prominence as confirmed ones.]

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
  global level is scale, not scheme; (iv) [A4.6 per-paper
  answer-F1 under the same pipeline].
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

### 3.7 Per-paper retrieval and answer F1 [A4.6 — placeholder]

[A4.6: setting — gold-paper retrieval, R3 pipeline, top_k = 10,
all 1,451 QASPER test questions, base primary, qwen/FT
exploratory, official evaluator run locally, code not vendored.]

[A4.6: determinism gate outcome — which registered configuration
passed (A10 probe 1 / probe 2), or the two-full-runs fallback
with both runs reported and the F1 difference against the
0.5-point rule, labelled gate-replaced-after-failure.]

[A4.6: headline answer F1 by question type, base arm, with CI;
exploratory arms in a separate table.]

[A4.6: disclosure sentence — local 3B with top-10 chunks is not
the standard full-paper QASPER setting and is not a leaderboard
entry.]

[A4.6: relation to the scale curve — N=1 retrieval bearing
0.6868 is the retrieval half of this setting; labels stay
separate.]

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
5. Blind human gap classification (25 cases) is pending; labels
   are outside this repository. RAGAS was dropped as unreliable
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
- D. [A4.6 appendix: evaluator version, mapping rule for
  abstention to Unanswerable, sensitivity without mapping.]
