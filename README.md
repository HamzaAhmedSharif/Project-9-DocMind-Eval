# Present but Not Answerable — Retrieval Quality vs Answerability, Measured

**Project 9 (DocMind-Eval).** When a RAG system answers wrong, was
the fact missing from the retrieved context — or present and still
not answered? This repo separates those two failure layers on 24
papers published after the generator's knowledge cutoff, so model
memory cannot inflate answer scores. The same ladder runs on the
famous Transformer paper as a contaminated control, making the
contamination effect itself measurable.

![Ladder figure](docs/figure-ladder.svg)

## Headline results (85 key facts, sealed traces)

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
  chunking made unusable. Hybrid retrieval cut it; aligned
  chunking cut it further (0.212 → 0.059).
- Pre-registered hypotheses: HY1 (hybrid), HY2 (contamination),
  HY4 (gap exists at baseline) **confirmed**; HY3 (chunking),
  HY5 (bearing → answered) **inconclusive** at this sample size;
  HY6 not run — its trigger did not fire. Inconclusive is reported
  at the same prominence as confirmed.
- On identical contexts, the base 3B answered more than the
  fine-tuned 3B (69 vs 63 at R3), and an exploratory qwen3:8b arm
  reached 72/85 — near the 77/85 bearing ceiling. At R3 the
  generator, not retrieval, is the binding constraint.
- A capped RAGAS sample was **dropped as unreliable** by the
  pre-registered rule (judge self-agreement kappa 0.282 < 0.80).

Every number traces to `docs/FACTS.md`; run reports are in
`reports/`, sealed traces and generations in `evaluation/results/`,
pre-registration in `evaluation/PREREG.md` (locked before the first
measurement run).

## Method in one paragraph

Fixed top_k = 10, one variable per rung. Dense all-MiniLM-L6-v2
(frozen) → cross-encoder rerank (Project 7.3 baseline) → + BM25/
dense RRF fusion → sentence-aligned chunking. Metrics are
deterministic (accept-pattern presence, evidence-sentence bearing,
frozen scorer answered) with paper-cluster bootstrap CIs
(10,000 resamples, seed 20261211). No parameter tuning on the
held-out set; sensitivities are labelled exploratory and never
select. Zero API cost: everything runs locally.

## Family

Project 6 DocMind Agent (multi-agent RAG) → Project 7 DocMind
Service (production RAG, reranker shipped) → Project 8 DocMind
FineTune (QLoRA generator) → **Project 9 (this repo: the held-out
evaluation)** → Project 10 capstone.

## Reproduce

```bash
pip install pytest ruff
python -m pytest
python scripts/check_claims.py
python scripts/make_figure.py
```

The test suite, claims check, and figure regeneration run anywhere
with Python 3.10+. Full measurement reproduction additionally needs
the local corpus (not redistributed; see License) and Ollama models,
as documented in `reports/` and `DECISIONS.md`.

## Limitations

85 facts resolve effects down to ~0.11 (power simulation in
`reports/power-sim.json`); smaller effects read as inconclusive,
not absent. One corpus, one embedder, one reranker, 3B-class
generators. Human blind gap classification (25 cases) is prepared
in `reports/E5-gap-sheet.md` and pending.

## License

MIT for code (see LICENSE/NOTICE). Corpus papers remain under
their own licenses (14× CC BY 4.0, 10× arXiv non-exclusive);
PDFs and chunk text are not redistributed in this repo.
