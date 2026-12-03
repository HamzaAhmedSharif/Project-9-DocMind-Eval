# FACTS — single source of truth

Every number quoted anywhere in this repo traces to a row here.
scripts/check_claims.py enforces the allowed/forbidden lists.

## Frozen inputs (E0, 2026-12-03)

| Item | Value | Source |
|---|---|---|
| HOLD questions | 96 (84 answerable, 12 unanswerable; 4 x 24 papers) | evaluation/frozen/holdout_questions.jsonl |
| HOLD SHA-256 | 43B7637E2841B81EEF50E8745B7275F2ABEADAEC5AF975C3423E631A5BE6A8B3 | PROVENANCE.json |
| Manifest papers | 24 (post-cutoff, fixed procedure) | evaluation/frozen/heldout_manifest.json |
| Manifest SHA-256 | 909253FE35904AA6AAEF2057F08D3B4B045C6FE1C7A9D4B19D0492D230E0B9B0 | PROVENANCE.json |
| Transformer control | 12 doc questions, 26 key facts | evaluation/frozen/p7_questions.py |

## Inherited baseline (Project 7 results — credited to P7, never re-claimed)

| Item | Value | Source |
|---|---|---|
| P7.3 S1 (A4 / B4) | 23/26, 24/26 | P7 docs/FACTS.md (b0d1f0f) |
| P7.3 retrieval ceiling C' | 26/26 | P7 docs/FACTS.md |
| P7.2 frozen ceiling C | 23/26 | P7 docs/FACTS.md |
| P7 S2 absent (corrected rule) | 3/4 (erratum pending Hamza approval) | P6-P7 erratum drafts, 2026-12-01 |

## P9 results

None yet. Rows land here only from sealed run outputs, with run
IDs, after the pre-registration locks.

## Forbidden claims (claims check enforces)

- Any P9 improvement number before a sealed run exists.
- Reranking as a P9 contribution (it is P7's).
- The old "4/4 abstention" lines for P6/P7 (superseded; corrected
  values above).
- The 61.5%->92.3% recall figure without its post-hoc-tuning
  caveat (tuned on the same 12 evaluation questions).
