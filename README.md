# Where RAG Loses the Answer

**A pre-registered study of where a RAG system drops evidence: in the search, at a chunk boundary, or in the model.**

**Short answer: it depends on how much you search.** With 24 papers, 77 of 85 facts arrive intact and the base 3B model answers 69, so search and model each lose about 8. On QASPER, growing the search from 1 paper to 414 drops per-question bearing recall from 0.687 to 0.216 (descriptive).

*Bearing: the evidence sentence arrives whole inside one retrieved chunk.*

![Evidence funnel figure](docs/figure-funnel.svg)

*Figure: evidence funnel at the reranked baseline and after hybrid search plus sentence-aligned chunking. Reranking (53 to 62 of 85) is Project 7.3's result, credited there.*

| Tested | 24 post-cutoff papers (85 facts) | QASPER (414 papers) | Verdict |
|---|---|---|---|
| Hybrid search (BM25 + dense) | 62 → 71 | +4.1 points | Confirmed on both |
| Sentence-aligned chunking | 71 → 77 | +4.4 points | Confirmed on QASPER, inconclusive on the small set |
| Six later changes, added step by step: newer embedder, bigger reranker, HyDE, paper routing, 100-word chunks, multi-query | 76 to 81 of 85 (descriptive) | -3.1 to +0.6 points, each against its registered comparator | None cleared the 3-point floor on QASPER |
| Answer text in context overstates usable evidence¹ | 16.5 points | 7.9 points | Confirmed on both |
| A 3B model answers more when the evidence is intact | inconclusive | +8.2 points (CI -2.1 to +18.4) | Inconclusive |

¹ At the reranked baseline (R1). Split sentences account for 6 of 14 gap facts (43%) on HOLD and 32 of 70 present-not-bearing cases (46%) on QASPER; the rest is the answer text matching elsewhere (spurious: 8 of 14 on HOLD, 38 of 70 on QASPER). HOLD cells count facts; QASPER cells are per-question averages.

Reranking (53 → 62 of 85) is Project 7.3's result, not this study's.
Abstention figures were corrected on 2026-12-24: see [ERRATA.md](ERRATA.md).

**Reproduce:** `pip install pytest ruff`, then `python scripts/reproduce.py --check`

Part of the DocMind series (evaluation chapter). Release v1.0.0-rc archived on Zenodo: [10.5281/zenodo.25809798](https://doi.org/10.5281/zenodo.25809798).

## Headline results — HOLD (85 key facts, sealed traces)

24 papers published after the generator's knowledge cutoff, so
this reduces the risk of model memory inflating answer scores; the Transformer paper
runs as a contaminated control, making the contamination effect
itself measurable (HY2 confirmed).

| Rung | Presence | Bearing | Gap_ret | Answered (FT 3B) |
|---|---|---|---|---|
| R0 dense | 71/85 | 53/85 | 0.212 | 58/85 |
| R1 +rerank* | 76/85 | 62/85 | 0.165 | 58/85 |
| R2 +hybrid BM25/RRF | 82/85 | 71/85 | 0.129 | 63/85 |
| R3 +sentence-aligned chunks | 82/85 | 77/85 | 0.059 | 63/85 |

\* Reranking is Project 7's result; R1 is the inherited baseline,
credited there, never re-claimed here.

- **Presence** = the fact's text appears somewhere in the retrieved
  context. **Bearing** = the whole evidence sentence sits inside
  one retrieved chunk, so a generator can actually use it.
  **Gap_ret = presence − bearing**: facts retrieval "found" but
  chunking made unusable (0.212 → 0.059 across the ladder).
- Pre-registered hypotheses: HY1 (hybrid), HY2 (contamination),
  HY4 (gap at baseline) **confirmed**; HY3 (chunking), HY5
  (bearing → answered) **inconclusive** at this sample size; HY6
  not run — its trigger did not fire. Inconclusive and refuted
  results are reported at the same prominence as confirmed ones.
- On identical contexts, the base 3B answered more than the
  fine-tuned 3B (69 vs 63 at R3), and an exploratory qwen3:8b arm
  (labelled exploratory, never a verdict) reached 72/85 — near
  the 77/85 bearing count. At R3 on the 24-paper HOLD corpus the generator, not retrieval, is
  the binding constraint; at QASPER scale retrieval is.
- A capped RAGAS sample was **dropped as unreliable** by the
  pre-registered rule (judge self-agreement kappa 0.282 < 0.80);
  its means are descriptive only.

## Replication at scale — QASPER (S1–S3)

Addendum A1 was committed before any QASPER result existed.
QASPER test split: 414 papers, 1,353 questions, 3,937 highlighted
evidence facts, same ladder and parameters, retrieval-only.

![QASPER figure](docs/figure-qasper.svg)

Bearing recall@10: R0 0.106 → R1 0.131 → R2 0.172 → R3 0.216
(levels are low because retrieval searches all 414 papers at once
and QASPER evidence spans are long; the rung differences are the
result). HY1b and HY3b **confirmed** (table above). HY4b
**refuted at floor**: on QASPER, presence requires the whole
evidence sentence contiguous in the concatenated top-10, which
essentially never happens unless one chunk already contains it, so
presence collapses to bearing and Gap_ret is exactly 0. We applied
the pre-registered definition literally and did not redefine it
after seeing results; HOLD's HY4 confirmation stands on its
accept-pattern presence definition, and the sets disagree on the
gap as defined. Secondary metrics: 150-word windows cut 16.3% of
QASPER evidence sentences, sentence-aligned chunking 7.2%
(HOLD: 8.2% → 0%); recall@25 pool and bearing MRR@10 rise at
every rung. Full report: `reports/S1-qasper-replication.md`.

A worked example from a CC BY paper — one evidence sentence cut by
a 150-word window, whole under aligned chunking — is in
`docs/worked-example.md`.

Every number traces to `docs/FACTS.md`; run reports are in
`reports/`, sealed traces in `evaluation/results/`,
pre-registration in `evaluation/PREREG.md` (locked before the
first measurement run) and `evaluation/ADDENDUM-A1-QASPER.md`.

## Method in one paragraph

Fixed top_k = 10, one variable per rung. Dense all-MiniLM-L6-v2
(frozen) → cross-encoder rerank (Project 7.3 baseline) → + BM25/
dense RRF fusion → sentence-aligned chunking. Metrics are
deterministic (presence, evidence-sentence bearing, frozen-scorer
answered) with paper-cluster bootstrap CIs (10,000 resamples,
seed 20261211). No parameter tuning on the held-out set;
sensitivities are labelled exploratory and never select. Zero API
cost: everything runs locally.

## Family

Project 6 DocMind Agent (multi-agent RAG) → Project 7 DocMind
Service (production RAG, reranker shipped) → Project 8 DocMind
FineTune (QLoRA generator) → **Project 9 (this repo: the
evaluation chapter)** → Project 10 capstone.

## Reproduce

```bash
pip install pytest ruff
python -m pytest && python scripts/check_claims.py && python scripts/ledger_check.py && python scripts/license_scan.py && python scripts/reproduce.py --check
```

Tests, claims check, and figure regeneration run anywhere with
Python 3.10+. Full measurement reproduction additionally needs the
local corpus (not redistributed; see License) and Ollama models,
as documented in `reports/` and `DECISIONS.md`.

## Quality ladder - stronger components (A2)

Addendum A2 was committed before any A2 result existed. On top of
R3, one variable per rung: R4 bge-small embedder, R5
bge-reranker-base, R6 HyDE query rewriting (local qwen3:8b).
QASPER bearing@10: R3 0.216 -> R4 0.222 -> R5 0.210 -> R6 0.179.
HY7, HY8, HY9 all **refuted at the pre-registered 0.03 floor**
(+0.006, -0.012, -0.031): stronger free local components did not
climb bearing, and HyDE hurt. HOLD descriptive bearing R4 78/85,
R5 81/85, R6 76/85. Cost rose (rerank 0.234 -> 0.333 s/question).
Full report: reports/A2-quality-ladder.md.

## Architecture ladder - routing, smaller chunks, multi-query (A3)

Addendum A3 was committed before any A3 result existed. On top of
the R3 sealed configuration: R7 paper routing (top-10 papers by
max chunk similarity, restricted hybrid+rerank), R8 sentence-
aligned 100-word chunks, R9 multi-query (3 local qwen3:8b
rephrasings, RRF-fused pools). QASPER bearing@10: R3 0.216 ->
R7 0.195 -> R8 0.175 -> R9 0.167. HY10, HY11, HY12 all
**refuted at the pre-registered 0.03 floor** (all deltas
negative). Routing recall was only 0.388: max-chunk paper
scoring misses the gold paper for most questions, so restriction
removes evidence before reranking. HOLD descriptive: R7 78/85,
R8 78/85, R9 77/85 (R3 sealed 77/85; routing recall 1.000 with
only 24 papers). Full report: reports/A3-architecture-ladder.md.

## Per-paper calibration - A4.6 (secondary, gate replaced after failure)

The determinism gate failed (A9.3: 14/20 twice; A10 probes:
11/20 and 10/20, bar 19/20), so A4.6 ran under the
pre-registered A10.5 fallback, labelled gate replaced after
failure: two full runs per arm with separate caches, an arm
reported only if Answer F1 differs by <=0.5 points. All
three arms are reported. Setting: per-paper gold-paper
retrieval, R3 top-10 chunks (not the full paper), all 1,451
QASPER test questions, official QASPER evaluator run
locally (code not vendored). Secondary and never combined
with the global results above; not a leaderboard claim.
Base is primary; qwen3:8b and FT are exploratory.

| Arm | Answer F1 run1 | Answer F1 run2 | Diff | Reported |
|---|---|---|---|---|
| base (primary) | 26.87 | 26.90 | 0.026pts | yes |
| qwen3:8b (exploratory) | 35.97 | 35.97 | 0.000pts | yes |
| FT (exploratory) | 44.56 | 44.56 | 0.000pts | yes |

20/1451 base answers differed between runs; qwen3:8b and
FT answers were identical across runs. Answer F1 by type
(run1): base extractive 0.2573, abstractive 0.1794,
boolean 0.5254, none 0.1481; qwen3:8b 0.3533 / 0.2253 /
0.4956 / 0.5537; FT 0.4042 / 0.2467 / 0.6857 / 0.7586.
FT scores highest on this metric, which does not make it
the better model: it was fine-tuned on QASPER's training
split, so short answers in the gold style are rewarded,
while on HOLD at R3 it answered fewer key facts than base
(63 against 69 of 85). The tests differ in set, scope and
metric, so the cause of the reversal cannot be isolated;
the FT arm is exploratory and revives no refuted Project 8
hypothesis. Official Evidence F1 is not interpretable here: the evaluator matches whole evidence paragraphs as exact strings, while our retrieval unit is a chunk of about 150 words. Evidence retrieval is measured by the bearing metrics.

On QASPER (per-paper setting), answer recall is level across the three models (0.60 to 0.63). The official F1 gap comes from precision, which goes with shorter answers (76, 45 and 20 words for base, qwen3:8b and FT). On span recall the order reverses: base 0.605, qwen3:8b 0.576, FT 0.447. Descriptive; no model is declared best.

| Arm | Type | n | P | R | F1 |
|---|---|---|---|---|---|
| base | overall | 1451 | 0.217 | 0.623 | 0.269 |
| base | extractive | 801 | 0.183 | 0.746 | 0.257 |
| base | abstractive | 338 | 0.134 | 0.517 | 0.179 |
| base | boolean | 204 | 0.525 | 0.569 | 0.525 |
| base | none | 108 | 0.148 | 0.148 | 0.148 |
| qwen3:8b | overall | 1451 | 0.303 | 0.626 | 0.360 |
| qwen3:8b | extractive | 786 | 0.268 | 0.734 | 0.353 |
| qwen3:8b | abstractive | 342 | 0.179 | 0.471 | 0.225 |
| qwen3:8b | boolean | 202 | 0.495 | 0.510 | 0.496 |
| qwen3:8b | none | 121 | 0.554 | 0.554 | 0.554 |
| FT | overall | 1451 | 0.406 | 0.603 | 0.446 |
| FT | extractive | 776 | 0.338 | 0.649 | 0.404 |
| FT | abstractive | 320 | 0.228 | 0.368 | 0.247 |
| FT | boolean | 210 | 0.686 | 0.686 | 0.686 |
| FT | none | 145 | 0.759 | 0.759 | 0.759 |

Full report: reports/A4-6-perpaper.md and
reports/A11-last-analysis.md; numbers in docs/FACTS.md.

## Corrections

2026-12-24 (Addendum A7, ERRATA.md): abstention numbers in
E5/A4.5/A6.5 were first computed with a banned phrase matcher
and are corrected from the same sealed generations. Corrected:
the fine-tuned generator abstains on 11/12 absent HOLD
questions at every rung (base 4/12 at R1, 5/12 at R3) — the
opposite direction from the superseded values. No hypothesis
verdict changes.

## Limitations

1. HOLD is 24 paper clusters / 85 facts: effects below ~0.11
   read as inconclusive, not absent. Cluster bootstrap CIs
   respect the 24-cluster structure; they cannot create
   information the sample does not contain. The QASPER
   replication (S1) covers retrieval effects; A4.6
   generation is a secondary per-paper calibration
   (gate replaced after failure), not a global
   generation result.
2. Multiplicity: HY1-HY12 plus addenda A1-A6 test many
   hypotheses with per-hypothesis floors/CIs and no family-wise
   correction; read confirmed/refuted verdicts with that in
   mind. Exploratory arms (qwen3:8b, sensitivities, A5 scale
   curve) are labelled exploratory/descriptive and never select
   or carry verdicts.
3. One corpus per set, one embedder, one reranker, 3B-class
   generators; QASPER is a public benchmark and the embedding/
   reranker models may have been exposed to its source corpus.
   Abstention is descriptive on 12 absent HOLD + 4 control
   questions (corrected 2026-12-24, see ERRATA.md).
4. Human blind gap classification (25 cases) was completed
   2026-12-31, but exact-label agreement was only 4/25
   (kappa 0.028), with non-identical label sets and no retrieved
   context shown; it does not validate the loss categories
   (reports/A4-7-blind-classification.md). A supplementary fresh-case run (A12) reached 9/25 agreement, kappa 0.161 (reports/A12-fresh-blind-classification.md). RAGAS was dropped as
   unreliable, so no judge-based
   quality claim is made. Non-CC-BY evidence text is hash-only
   in this repo (see License), so bearing cannot be recomputed
   for those facts from the repo alone; sealed traces remain.

## License

MIT for code (see LICENSE/NOTICE). Corpus papers remain under
their own licenses (14 CC BY 4.0, 10 arXiv non-exclusive).
Exact claim, verified by scripts/license_scan.py in CI: no
committed file outside the sealed generation outputs contains
a run of 25 or more contiguous words from a non-CC-BY paper's
known evidence sentences; non-CC-BY evidence rows carry
SHA-256 hashes instead of text (2026-12-24; earlier commits
were not rewritten). CC BY evidence sentences (50 rows) are
retained with attribution in docs/ATTRIBUTION.md, plus the
single CC BY worked example. Sealed generation files are
model outputs and may quote context; they are hash-sealed and
excluded from the scan, as disclosed in NOTICE. QASPER data
is not redistributed; traces carry IDs, scores, and flags.
