# A4.5 HOLD oracle-context ceiling (sealed)

Addendum A4 v2. Context = key-fact evidence sentences only.
This is a generator ceiling and may be easier than real use;
labelled that way everywhere. 288 generations (96 HOLD
questions x FT/base/qwen3:8b), prompt p7-v3, greedy, seed
20261211. Determinism check first 20 FT: 20/20 identical.

| Generator | Answered facts | Rate | Abstention absent |
|---|---|---|---|
| FT docmind-ft | 73/85 | 0.8588 | 0/12 † |
| Base llama3.2:3b q8_0 | 77/85 | 0.9059 | 10/12 † |
| qwen3:8b exploratory | 80/85 | 0.9412 | 10/12 † |

Against R3 retrieved-context answered 63/69/72, oracle
context adds about 10/8/8 facts: context composition and
retrieval loss are material, and even with gold evidence
only, no generator reaches 85/85. FT abstention collapses
to 0/12 when absent questions receive empty oracle context. †
SUPERSEDED 2026-12-24 (A7): abstention column used the banned
P7 matcher. Corrected (P8 primary rule, same sealed
generations): FT 11/12, base 9/12, qwen 9/12. The collapse
claim is withdrawn. See ERRATA.md.

Note: qwen3:8b had been removed under keep-9B-only; it was
re-pulled (same digest 500a1f067a9f) to avoid silent model
substitution. Source: reports/A4-5-hold-summary.json;
evaluation/results/generations_a4_5_hold.jsonl.

Claims-rule note: oracle mentions in this report are coverability bounds; pool@100 = 0.345.
