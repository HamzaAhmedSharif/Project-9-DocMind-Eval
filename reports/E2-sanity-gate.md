# E2 sanity gate (2026-12-16): PASS after diagnosis

Gate (plan E2.3): R0 presence 23/26, R1 presence 26/26 on control.
First run failed (22/26, 23/26). Diagnosis chain, each step literal:

1. Corpus ceiling 26/26; chunking identical to P7 (150/25, 49 chunks).
2. Reranker batching ruled out: batch1/sub5/full all 23/26
   (fastembed TextCrossEncoder).
3. P7 exact stack (fastembed batch32 + direct ORT reranker):
   still 22/23. Chunk texts differ from P7 frozen chunks.json
   (3/49 identical) — extraction drift shifts the word stream.
4. Vendored P7 frozen control chunks + reference vectors
   (sentence-transformers 3.2.1): R0 22, R1 25 with paper_regex.
5. Presence pattern corrected to answer_regex (the accept
   patterns; ceiling C was computed that way): **R0 23/26,
   R1 26/26 at batch1 and batch5. Gate PASS.**

Decisions recorded: control corpus = vendored P7 frozen chunks +
reference vectors (the P7.3 system exactly); presence uses accept
patterns per PREREG.md; reranker = direct ORT scoring core
vendored from P7 rerank.py at batch size 1 (prereg-conformant,
gate-identical to sub5). HOLD extraction/embeddings remain P9's
own pypdf + fastembed pipeline as pre-registered.
