# E5 exploratory addendum — stronger generator (post-hoc)

Added 2026-12-18 after E5 sealed, Hamza-approved. **Exploratory
only: does not enter any HY verdict.** qwen3:8b (think off,
temperature 0, seed 20261211, num_predict 300) on the sealed R1/R3
HOLD contexts, same p7-v3 prompt, 84 answerable questions,
85 facts. Absent questions not run, so no abstention number.

| rung | presence | bearing | FT answered | base answered | qwen3:8b answered |
|---|---|---|---|---|---|
| R1 | 76/85 | 62/85 | 58/85 | 66/85 | **66/85** |
| R3 | 82/85 | 77/85 | 63/85 | 69/85 | **72/85** |

Bleed 1/85 at each rung. Reading: on identical contexts the
answered rate tracks generator strength and approaches the bearing
ceiling (72 vs 77 at R3); the fine-tuned 3B, not retrieval, is the
binding constraint at R3. Generations:
`evaluation/results/generations_qwen_exploratory.jsonl`; summary:
`reports/E5-qwen-exploratory-summary.json`.
