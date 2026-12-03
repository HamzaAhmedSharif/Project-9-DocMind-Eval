# Frozen inputs (read-only)

Vendored at E0 from Project 7 / Project 8 with SHA-256 recorded in
`PROVENANCE.json`. Tests verify every hash on each run; a mismatch
fails CI. These files are never edited in this repo — corrections
follow the measurement-bug exception (failing test first, rule
committed, recompute from sealed outputs, originals kept as
superseded) and are Class C (Hamza only).

- `holdout_questions.jsonl` — 96 questions (84 answerable, 12
  unanswerable; 4 per paper x 24 post-cutoff papers). Authored in
  P8; P8 never trained on these papers.
- `heldout_manifest.json` — the 24-paper manifest (fixed
  submission-date procedure, no cherry-picking).
- `p7_questions.py`, `p7_scoring.py` — P7's frozen copies of the
  P6 question set and scorer (Transformer control: 12 doc
  questions, 26 key facts). The vendored abstention phrase-matcher
  in the P6/P7 scorer is BANNED in P9; P9 uses the corrected
  primary abstention rule from P8 (see docs/PREREGISTRATION.md).
