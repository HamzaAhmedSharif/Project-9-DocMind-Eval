# Where RAG Loses the Answer

## DocMind Eval: a pre-registered evaluation of evidence loss in retrieval-augmented generation

**Project 9 in the DocMind series · Release v1.0.0 · Archive DOI: [10.5281/zenodo.258809797](https://doi.org/10.5281/zenodo.258809797)**

Retrieval can return the answer text without returning it in a form a generator can use. This project measures where evidence is lost: during search, at a chunk boundary, or during generation.

The study uses a small post-cutoff corpus for controlled measurement and QASPER for replication at larger scale. Confirmed, inconclusive, and refuted results are reported with equal prominence.

> **Bearing** means the evidence sentence arrives whole inside one retrieved chunk.

![Evidence funnel across the retrieval ladder](docs/figure-funnel.svg)

*Evidence funnel for the HOLD corpus. The reranking step, from 53/85 to 62/85 bearing facts, is Project 7.3's result and is credited to Project 7. It is the inherited baseline for this study, not a Project 9 contribution.*

## Executive summary

- **Hybrid search improved bearing in both corpora.** On HOLD, bearing rose from 62/85 to 71/85 (+0.106, adjusted p = 0.016). On QASPER, the gain was +0.041 (adjusted p = 0.014). HY1 and HY1b were confirmed.
- **Sentence-aligned chunking was confirmed on QASPER, but remained inconclusive on HOLD.** HOLD bearing rose from 71/85 to 77/85 (+0.071, adjusted p = 0.30). QASPER bearing rose by +0.044 (adjusted p = 0.001).
- **Answer-string presence overstates usable evidence.** At R1, the HOLD gap was 16.5 percentage points, split into 6/14 fragment cases and 8/14 spurious cases. The QASPER reachable gap was 7.9 percentage points, split into 32/70 fragment cases and 38/70 spurious cases.
- **Six later alternatives did not clear the registered 3-point QASPER floor:** newer embedder (+0.6 points), bigger reranker (-1.2), HyDE (-3.1), paper routing (-2.1), 100-word chunks (-2.0), and multi-query (-0.8), each measured against its registered comparator.
- **Corpus scale changed the absolute level.** Descriptive per-question bearing at R3 was 0.687 when searching 1 paper and 0.216 when searching 414 papers.
- **The relationship between bearing and answering remained inconclusive.** HY5 and HY5c were inconclusive. On QASPER, bearing minus present-not-bearing was +8.2 percentage points, with a 95% confidence interval from -2.1 to +18.4 points.

## What this project demonstrates

This repository is an evaluation-engineering project, not a production question-answering service. It demonstrates:

- pre-registered hypothesis design with explicit decision floors;
- controlled retrieval experiments in which one variable changes per rung;
- replication across a small post-cutoff corpus and a larger public benchmark;
- deterministic evidence metrics that separate answer presence from usable evidence;
- paper-cluster bootstrap confidence intervals;
- complete reporting of negative, inconclusive, and corrected results;
- sealed traces, a claims ledger, and reproducibility checks;
- local execution with zero API cost.

## Key results

| Question | HOLD | QASPER | Interpretation |
|---|---:|---:|---|
| Does hybrid search improve bearing? | 62/85 → 71/85; +0.106; adjusted p = 0.016 | +0.041; adjusted p = 0.014 | HY1/HY1b confirmed on both |
| Does sentence-aligned chunking improve bearing? | 71/85 → 77/85; +0.071; adjusted p = 0.30 | +0.044; adjusted p = 0.001 | Confirmed on QASPER; inconclusive on HOLD |
| Does answer presence overstate usable evidence? | 16.5-point gap at R1; 6/14 fragment, 8/14 spurious | 7.9-point reachable gap at R1; 32/70 fragment, 38/70 spurious | Presence and bearing measure different things |
| Do intact evidence sentences produce more answers? | HY5 inconclusive | HY5c inconclusive; +8.2 points, CI [-2.1, +18.4] | Not established at the registered floor |
| Did later alternatives clear the QASPER floor? | Descriptive only | +0.6 to -3.1 points across six alternatives | None cleared the 3-point floor |

HOLD cells count key facts. QASPER retrieval results are per-question averages unless stated otherwise.

## Definitions

**Presence** means the answer text appears somewhere in the retrieved top 10.

**Bearing** means the evidence sentence arrives whole inside one retrieved chunk.

**Present-not-bearing** means the answer text is present, but the complete evidence sentence is not contained in one retrieved chunk. These cases are divided into:

- **Fragment:** the retrieved text overlaps the evidence sentence, but the sentence has been split.
- **Spurious:** the answer text appears elsewhere without the supporting evidence sentence arriving whole.

**Gap** is the difference between presence and bearing under the definition registered for the relevant analysis. Every gap result in this README is accompanied by its fragment/spurious split.

## Study design

### HOLD corpus

HOLD contains:

- 24 post-cutoff papers;
- 96 questions;
- 84 answerable questions;
- 12 unanswerable questions;
- 85 key facts.

The post-cutoff design reduces the opportunity for generator memorisation to inflate answer scores. A separate closed-book control was used for the registered HY2 contrast.

### QASPER replication

The global QASPER retrieval replication covers 414 papers and 1,353 questions. The same retrieval ladder and parameters were applied while searching across the full corpus.

A separate per-paper calibration uses all 1,451 QASPER test questions with gold-paper retrieval. That calibration is secondary and is not combined with the global retrieval results.

### Retrieval ladder

| Rung | Configuration | Purpose |
|---|---|---|
| R0 | Dense retrieval | Initial retrieval baseline |
| R1 | Dense retrieval + reranking | Inherited Project 7.3 baseline |
| R2 | Hybrid BM25/dense fusion + reranking | Tests hybrid search |
| R3 | R2 + sentence-aligned chunking | Tests chunk-boundary alignment |

The top 10 chunks were retained at every rung. One variable changed at a time, and no parameter was tuned on the held-out set.

The dense retriever used frozen `all-MiniLM-L6-v2` embeddings. Hybrid retrieval combined BM25 and dense results using reciprocal-rank fusion before reranking. Sentence-aligned chunks targeted approximately 150 words without cutting a sentence.

Reranking improved HOLD bearing from 53/85 to 62/85. That result belongs to Project 7.3, is credited to Project 7, and is never claimed as a Project 9 contribution.

### Statistical approach

Primary comparisons were registered before the relevant results were examined. Confidence intervals used paper-cluster bootstrap resampling with 10,000 resamples and seed `20261211`. Verdicts were recorded as confirmed, inconclusive, or refuted against the registered floors. Exploratory analyses are labelled as exploratory and do not select a configuration or carry a verdict.

## Results

### HOLD retrieval ladder

| Rung | Presence | Bearing | Gap | Fine-tuned generator answered |
|---|---:|---:|---:|---:|
| R0: dense | 71/85 | 53/85 | 0.212 | 58/85 |
| R1: + reranking* | 76/85 | 62/85 | 0.165 | 58/85 |
| R2: + hybrid search | 82/85 | 71/85 | 0.129 | 63/85 |
| R3: + sentence-aligned chunking | 82/85 | 77/85 | 0.059 | 63/85 |

\* R1 is the inherited Project 7.3 baseline. The R0-to-R1 reranking gain is credited to Project 7.

Hybrid search increased HOLD bearing from 62/85 to 71/85 (+0.106, adjusted p = 0.016), confirming HY1.

Sentence-aligned chunking increased HOLD bearing from 71/85 to 77/85 (+0.071, adjusted p = 0.30). This result was inconclusive on HOLD and is not described as confirmed on that corpus.

At R1, the HOLD presence-bearing gap was 16.5 percentage points. Of the 14 gap facts, 6 were fragment cases and 8 were spurious cases.

### QASPER replication at scale

![QASPER bearing across the retrieval ladder](docs/figure-qasper.svg)

QASPER bearing recall@10 increased across the ladder:

| Rung | Bearing recall@10 |
|---|---:|
| R0: dense | 0.106 |
| R1: + reranking | 0.131 |
| R2: + hybrid search | 0.172 |
| R3: + sentence-aligned chunking | 0.216 |

Hybrid search produced a QASPER gain of +0.041 (adjusted p = 0.014), confirming HY1b. Sentence-aligned chunking produced a further gain of +0.044 (adjusted p = 0.001), confirming the chunking hypothesis on QASPER.

The absolute QASPER levels reflect global retrieval across 414 papers and long evidence spans. The registered rung differences are the primary result.

Under the original QASPER presence definition, presence collapsed to bearing, so HY4b was refuted at its floor. The definition was applied as registered rather than revised after the result was known. A later reachable-subset analysis estimated a 7.9-point gap at R1, comprising 32/70 fragment cases and 38/70 spurious cases.

### Corpus scale

![Descriptive bearing as searchable corpus size increases](docs/figure-scale.svg)

A descriptive scale analysis varied the number of searchable papers while keeping the gold paper inside the searchable set. Per-question bearing at R3 was:

| Searchable papers | R3 per-question bearing |
|---:|---:|
| 1 | 0.687 |
| 16 | 0.424 |
| 64 | 0.324 |
| 207 | 0.254 |
| 414 | 0.216 |

This analysis is descriptive and carries no hypothesis verdict. It shows why absolute bearing levels from per-paper retrieval and global retrieval should not be compared as though the search task were identical.

Within the 24-paper HOLD corpus at R3, the generator was the binding constraint. Within the 414-paper QASPER corpus, retrieval was the binding constraint. These are corpus-scoped findings, not general claims about RAG systems.

### Generation and answerability

On identical HOLD R3 contexts, the base 3B generator answered 69/85 key facts and the fine-tuned 3B generator answered 63/85. An exploratory qwen3:8b arm answered 72/85; that arm is descriptive and does not carry a verdict.

HY5 was inconclusive on HOLD. HY5c was also inconclusive on QASPER: bearing minus present-not-bearing was +8.2 percentage points, with a 95% confidence interval from -2.1 to +18.4 points. The study therefore does not establish the registered answerability effect, even though the point estimate was positive.

A capped RAGAS sample was dropped under the pre-registered reliability rule after judge self-agreement reached only kappa 0.282 against a required 0.80. No judge-based quality claim is made.

### Corrected abstention results

Abstention is reported on both sides: correct abstention when the answer is absent and false abstention when the question is answerable. The values below use the corrected rule recorded in [ERRATA.md](ERRATA.md).

| Generator at HOLD R3 | Correct abstention on absent questions | False abstention on answerable questions |
|---|---:|---:|
| Fine-tuned 3B | 11/12 | 2/84 |
| Base 3B | 5/12 | 0/84 |

The fine-tuned generator abstained on 11/12 absent HOLD questions at every rung. Its higher correct-abstention count came with 2/84 false abstentions at R3, while the base generator recorded 5/12 correct abstentions and 0/84 false abstentions at R3.

### Six later alternatives

After R3, six alternatives were measured against their registered comparators. None cleared the 3-point QASPER bearing floor.

| Alternative | QASPER bearing change |
|---|---:|
| Newer embedder | +0.6 points |
| Bigger reranker | -1.2 points |
| HyDE query rewriting | -3.1 points |
| Paper routing | -2.1 points |
| 100-word chunks | -2.0 points |
| Multi-query retrieval | -0.8 points |

These are refuted results at the registered floor, not omitted experiments. Full details are available in [reports/A2-quality-ladder.md](reports/A2-quality-ladder.md) and [reports/A3-architecture-ladder.md](reports/A3-architecture-ladder.md).

### Per-paper QASPER calibration

The A4.6 calibration is a secondary analysis. It used gold-paper retrieval, R3 top-10 chunks rather than the full paper, and all 1,451 QASPER test questions. The original determinism gate failed, so the registered two-full-runs fallback was used and the analysis is labelled “gate replaced after failure.”

| Generator arm | Answer F1, run 1 | Answer F1, run 2 | Role |
|---|---:|---:|---|
| Base 3B | 26.87 | 26.90 | Primary |
| qwen3:8b | 35.97 | 35.97 | Exploratory |
| Fine-tuned 3B | 44.56 | 44.56 | Exploratory |

The fine-tuned arm's 44.56 Answer F1 is an exploratory result in this secondary per-paper setting. It does not establish that the fine-tuned generator is preferable overall: it was trained on the QASPER training split, so short answers in the expected style may be rewarded by the metric. On HOLD R3, the same fine-tuned generator answered 63/85 key facts compared with 69/85 for the base generator. The corpora, retrieval scope, and metrics differ, so the cause of the difference cannot be isolated. This result does not revive any Project 8 hypothesis.

Evidence retrieval in this project is assessed using the bearing metrics because the official evaluator's exact evidence-paragraph matching is not directly comparable with this study's approximately 150-word retrieval chunks.

Full details are available in [reports/A4-6-perpaper.md](reports/A4-6-perpaper.md) and [reports/A11-last-analysis.md](reports/A11-last-analysis.md).

### Diagnostic ceilings

The QASPER R3 oracle@10 coverability bound was 0.8484, while the retrieval stack's own candidate pool@100 = 0.345. The bound is therefore a diagnostic coverability calculation, not attainable headroom for the measured stack.

In the HOLD gold-evidence context condition, the fine-tuned, base, and exploratory qwen3:8b generators answered 73/85, 77/85, and 80/85 key facts respectively; the corresponding global QASPER candidate pool@100 = 0.345. Gold-evidence contexts may be easier than retrieved contexts and are reported only as a diagnostic ceiling.

### Blind classification of loss categories

A12 blind classification reached 20/25 exact-label agreement, with Cohen's kappa of 0.738. The loss categories nevertheless remain descriptive only and are not treated as human-validated. No headline result depends on them.

## Hypothesis summary

| Hypothesis | Result |
|---|---|
| HY1: hybrid search on HOLD | Confirmed |
| HY1b: hybrid search on QASPER | Confirmed |
| HY2: closed-book control contrast | Confirmed |
| HY3: sentence-aligned chunking on HOLD | Inconclusive |
| Chunking replication on QASPER | Confirmed |
| HY4: HOLD presence-bearing gap at R1 | Confirmed; 6/14 fragment, 8/14 spurious |
| HY4b: original QASPER gap definition | Refuted at floor |
| HY4c: QASPER reachable gap | Confirmed; 32/70 fragment, 38/70 spurious |
| HY5: bearing and answering on HOLD | Inconclusive |
| HY5c: bearing and answering on QASPER | Inconclusive |
| HY6 | Not run; its registered trigger did not fire |
| HY7-HY12: six later alternatives | Refuted at the 3-point QASPER floor |

## Reproducibility

Run the public checks with:

```bash
pip install pytest ruff
python -m pytest
python scripts/check_claims.py
python scripts/ledger_check.py
python scripts/license_scan.py
python scripts/reproduce.py --check
```

The tests, claims check, ledger check, licence scan, and figure checks run with Python 3.10 or later. Full measurement reproduction also requires the local corpus, which is not redistributed, and the local Ollama models documented in the reports and [DECISIONS.md](DECISIONS.md).

Every reported number traces to [docs/FACTS.md](docs/FACTS.md). Supporting material is organised as follows:

| Location | Contents |
|---|---|
| [docs/technical-note.md](docs/technical-note.md) | Technical summary of the study |
| [docs/data-card.md](docs/data-card.md) | Dataset construction and scope |
| [docs/model-card.md](docs/model-card.md) | Retrieval components and generator arms |
| [docs/preregistration-trail.md](docs/preregistration-trail.md) | Registration and addendum trail |
| [reports/](reports/) | Run reports and sealed summary files |
| [evaluation/PREREG.md](evaluation/PREREG.md) | Original pre-registration |
| [ERRATA.md](ERRATA.md) | Corrections and superseded values |

A worked example showing an evidence sentence split by fixed-length chunking and retained whole by sentence-aligned chunking is available in [docs/worked-example.md](docs/worked-example.md).

## Limitations

1. **HOLD is small.** It contains 24 paper clusters and 85 key facts. Effects below approximately 0.11 may remain inconclusive rather than absent. Cluster bootstrap intervals respect the sample structure but cannot create information that the sample does not contain.
2. **Many hypotheses were tested.** HY1-HY12 and the registered addenda use per-hypothesis floors and intervals without a family-wise correction. Verdicts should be read with that multiplicity in mind.
3. **The component scope is narrow.** The study uses one corpus per evaluation set, one principal embedder, one reranker, and 3B-class generators, with an exploratory 8B arm. Results should not be generalised to other corpora, languages, model classes, or production workloads without further measurement.
4. **QASPER is public.** Its source corpus may have been seen by the embedding or reranking models. The HOLD corpus is described as post-cutoff, and no stronger memorisation claim is made.
5. **Generation determinism was imperfect.** Greedy local generation failed the registered determinism gate, so the per-paper calibration used the registered two-run fallback and remains secondary.
6. **Loss categories are descriptive.** A12 blind classification reached 20/25 exact-label agreement with Cohen's kappa of 0.738, but the categories are not treated as human-validated and no headline depends on them.
7. **Some evidence cannot be redistributed.** Non-CC-BY evidence rows are represented by hashes rather than text, so bearing for those facts cannot be recomputed from this repository alone. Sealed traces are retained as documented.

## Place in the DocMind series

Project 6, DocMind Agent, explored multi-agent RAG. Project 7, DocMind Service, built the production-oriented RAG service and produced the reranking result used here as the inherited R1 baseline. Project 8, DocMind FineTune, produced the fine-tuned generator arm. **Project 9, DocMind Eval, is the evaluation chapter.** Project 10 is the planned capstone.

## Corrections

Abstention values were corrected on 2026-12-24 after an incorrect matcher was identified. The corrected values in this README are the fine-tuned generator at 11/12 correct abstentions with 2/84 false abstentions at R3, and the base generator at 5/12 correct abstentions with 0/84 false abstentions at R3. See [ERRATA.md](ERRATA.md) for the correction record. No hypothesis verdict changed.

## Citation and release

Release **v1.0.0** is archived with DOI [10.5281/zenodo.258809797](https://doi.org/10.5281/zenodo.258809797). Citation metadata is provided in [CITATION.cff](CITATION.cff).

## Licence

Code in this repository is released under the MIT Licence; see [LICENSE](LICENSE) and [NOTICE](NOTICE).

Corpus papers remain under their own licences: 14 are CC BY 4.0 and 10 are available under arXiv non-exclusive terms. CC BY evidence is retained with attribution in [docs/ATTRIBUTION.md](docs/ATTRIBUTION.md). Non-CC-BY evidence rows carry SHA-256 hashes instead of text. QASPER data is not redistributed; traces contain identifiers, scores, and flags.
