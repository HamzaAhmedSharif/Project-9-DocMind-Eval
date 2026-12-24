# A8.1 Abstention confusion matrices (2026-12-24)

P8 primary rule. Both sides always: correct abstention on absent-answer questions and false abstention on answerable questions.

| context | TP | FN | FP | TN | correct abstention (absent) | false abstention (answerable) |
|---|---:|---:|---:|---:|---|---|
| ft_R1_hold | 11 | 1 | 5 | 79 | 11/12 | 5/84 |
| ft_R3_hold | 11 | 1 | 2 | 82 | 11/12 | 2/84 |
| base_R1_hold | 4 | 8 | 1 | 83 | 4/12 | 1/84 |
| base_R3_hold | 5 | 7 | 0 | 84 | 5/12 | 0/84 |
| qwen_R1_hold_answerable_only | 0 | 0 | 2 | 82 | None | 2/84 |
| qwen_R3_hold_answerable_only | 0 | 0 | 0 | 84 | None | 0/84 |
| ft_oracle_hold | 11 | 1 | 6 | 78 | 11/12 | 6/84 |
| base_oracle_hold | 9 | 3 | 1 | 83 | 9/12 | 1/84 |
| qwen_oracle_hold | 9 | 3 | 1 | 83 | 9/12 | 1/84 |

qwen exploratory HOLD rows cover answerable questions only, so no absent side exists for R1/R3; oracle rows cover all 96 HOLD questions. Control truth loaded from frozen control file when present: False.

Oracle-context rows are a ceiling condition; pool@100 = 0.345 for the global QASPER pool (A4.1).
