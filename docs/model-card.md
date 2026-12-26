# Model card — systems measured in Project 9

Project 9 trains nothing. It measures a retrieval ladder and
three generators on identical contexts. This card records what
each component is, how it was run, and what the measurements do
and do not support.

## Retrieval stack (one variable per rung, top_k = 10)

| Rung | Change | Component |
|---|---|---|
| R0 | Dense only | all-MiniLM-L6-v2 embeddings (fastembed ONNX, frozen), 150/25-word chunks |
| R1 | + rerank (Project 7 baseline) | Xenova/ms-marco-MiniLM-L-6-v2 int8 cross-encoder, batch size 1, dense top-25 to top-10 |
| R2 | + hybrid fusion | BM25 (Okapi k1=1.5, b=0.75, lowercase tokens, fixed stopwords, no stemming) fused with dense by RRF (k=60), then reranked as R1 |
| R3 | + sentence-aligned chunks | Target 150 words, never cutting a sentence, whole-sentence overlap of at least 25 words, hard maximum 250 words |

Reranking is Project 7's result; R1 is the inherited baseline and
the R0-to-R1 gain is credited there. Later levers measured on top
of R3 and refuted at their pre-registered floors: bge-small
embedder, bge-reranker-base, HyDE query rewriting (A2, HY7-HY9);
paper routing, 100-word aligned chunks, multi-query (A3,
HY10-HY12). Refuted levers stay in the tables.

Headline retrieval outcome: HOLD bearing 53/85 (R0) to 62/85
(R1) to 71/85 (R2) to 77/85 (R3); QASPER question-unit bearing
0.106 to 0.131 to 0.172 to 0.216. Hybrid and aligned chunking
are confirmed on QASPER (+0.041 and +0.044); aligned chunking is
inconclusive on HOLD alone (+0.071, CI touches 0). Both readings
are stated wherever the result is quoted.

## Generators

| Arm | Model | Role |
|---|---|---|
| Fine-tuned | docmind-ft q8_0 (QLoRA fine-tune of Llama 3.2 3B Instruct, Project 8) via Ollama | Primary on HOLD; excluded from QASPER generation |
| Base | llama3.2:3b-instruct-q8_0 via Ollama | Control on HOLD; primary on QASPER HY5c |
| Exploratory | qwen3:8b via Ollama, think off | Exploratory only, never a verdict, never selects |

Decoding is greedy (temperature 0, fixed seed 20261211,
num_predict 200, num_ctx 8192) with the frozen p7-v3 prompt and
chunks ordered by final rank. The fine-tuned artifact derives
from Llama 3.2 3B Instruct and carries the Llama 3.2 Community
License; it is not distributed by this repository. Code here is
MIT (see `LICENSE` / `NOTICE`).

Measured generation outcomes:

- On identical HOLD contexts the base arm answered more than the
  fine-tuned arm (R3: 69/85 against 63/85); at R3 on the 24-paper HOLD corpus the generator,
  not retrieval, is the binding constraint; at QASPER scale
  retrieval is. This is an
  exploratory comparison, consistent with Project 8's refuted
  generator hypotheses, which stay refuted.
- Abstention, corrected rule (A7), both sides: on absent HOLD
  questions the fine-tuned arm abstains 11/12 at every rung and
  the base arm 5/12 at R3 (4/12 at R1); false abstention on
  answerable questions is 2/84 (fine-tuned, R3) and 0/84 (base,
  R3). The fine-tune abstains far more and answers less.
- HY5c on QASPER (base arm, pooled R1+R3): answered rate bearing
  0.637, fragment 0.533, spurious 0.568, neither 0.033; bearing
  minus present-not-bearing 0.0815 [-0.0206, 0.1842] against a
  0.15 floor, so HY5c is **inconclusive**.

## Determinism caveat

Greedy decoding through Ollama was not perfectly reproducible on
long prompts: the A9.3 determinism gate scored 14/20 identical
reruns twice against a 95% requirement, which stopped A4.6
before it ran. The A9.1 noise audit (200 contexts regenerated
twice) found 0 answered-flag flips, so the sealed HY5c contrast
is not explained by this noise, but any future generation run
must pass the registered gate (Addendum A10 probes) or use the
registered two-full-runs fallback, labelled as such.

## Intended use and limits

- Intended: a measured, reproducible comparison of retrieval
  schemes and small local generators for document question
  answering, at zero API cost, everything running locally.
- Not a production system and not a claim about larger models,
  other corpora, or other languages. One embedder, one reranker,
  3B-class generators, English computer-science papers.
- No parameter was tuned on the held-out set; sensitivities are
  labelled exploratory and never select a configuration.

## A4.6/A11 outcome

Per-paper Answer F1 base 26.87/26.90, qwen3:8b 35.97/35.97, FT 44.56/44.56 (gate replaced after failure). FT was fine-tuned on QASPER's training split, so gold-style short answers are rewarded; on HOLD R3 FT answered 63/85 against base 69/85. FT arm exploratory; no refuted Project 8 hypothesis is revived. Official Evidence F1 is not interpretable here: the evaluator matches whole evidence paragraphs as exact strings, while our retrieval unit is a chunk of about 150 words. Evidence retrieval is measured by the bearing metrics.
