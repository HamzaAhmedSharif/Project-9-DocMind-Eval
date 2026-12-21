# E7 cold-read check (2026-12-21)

Method: read only the README first screen (title, one-sentence
result, figure, three-number table) as a fresh reader, then answer
three questions from that alone. Fixes applied where an answer
was unclear are noted.

1. **What was measured?** Whether retrieved context contains
   evidence whole inside one chunk (bearing) vs merely present,
   across a dense → rerank → hybrid → aligned-chunking ladder, on
   post-cutoff papers and QASPER. Clear from title + first
   sentence + table. Fix applied: "bearing recall" is defined in
   the first sentence, not left to the table.
2. **What was found?** Hybrid and aligned chunking raise bearing
   (confirmed at QASPER scale; chunking inconclusive on the small
   HOLD set); evidence can be present but not bearing at baseline
   on HOLD; the 3B generator becomes the constraint. Clear;
   outcome words are in the table, inconclusive/refuted not
   buried. Fix applied: HY4b refutation carries its definitional
   reason in the table cell itself.
3. **What are the limits?** Not on the first screen — limits sit
   in their own section (HOLD size, single models, pending blind
   classification, RAGAS dropped). Acceptable: the three-number
   table already shows inconclusive/refuted outcomes up front, so
   a first-screen reader is not misled; full limits are one scroll
   away and numbered.

Verdict: first screen passes; no claim on it exceeds FACTS.md.
