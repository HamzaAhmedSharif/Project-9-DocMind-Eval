# Project 9: DocMind-Eval — Retrieval Quality vs Answerability, Measured

**Status: E0 scaffold. No P9 results exist yet.** Pre-registration
is in draft (`docs/PREREGISTRATION.md`) and locks before the first
measurement run. This README claims nothing until FACTS.md carries
a verified number.

When a RAG system answers wrong, was the fact missing from the
retrieved context — or present and still not answered? Project 9
separates those two failure layers on 24 papers published after
the model's knowledge cutoff, so model memory cannot inflate the
answer scores. The same ladder runs on the famous Transformer
paper as a contaminated control, making the contamination effect
itself measurable.

## The ladder (fixed top_k = 10, one variable per rung)

R0 dense-only -> R1 + cross-encoder rerank (Project 7.3's shipped
system = the baseline) -> R2 + hybrid BM25/dense fusion (RRF) ->
R3 + chunking variant -> R4 optional query rewriting.

Reranking is a Project 7 result (S1 23/26 and 24/26, ceiling
26/26) and is credited there; Project 9 claims only what it adds
after that baseline.

## Family

Project 6 DocMind Agent (multi-agent RAG) -> Project 7 DocMind
Service (production RAG, reranker shipped) -> Project 8 DocMind
FineTune (QLoRA generator) -> **Project 9 DocMind-Eval (this
repo: the held-out evaluation)** -> Project 10 capstone.

## Reproduce

```powershell
python -m pytest --basetemp=B:\p9\pytest-tmp-fresh
python scripts\check_claims.py
```

Results, when they exist, will be generated from sealed run
outputs into `docs/FACTS.md` — the single source of truth for
every number in this repo.
