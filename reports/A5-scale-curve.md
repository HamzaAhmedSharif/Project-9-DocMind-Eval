# A5 corpus-scale curve (sealed, descriptive)

Addendum A5. Same pipeline, searchable corpus size varies.
Disjoint seeded blocks (seed 20261211), gold paper always
inside block. No verdict, no selection. N=1 is per-paper
retrieval (retrieval half of A4.6, labels separate);
N=414 is sealed global and reproduces it (R0 0.106,
R3 0.216 question-unit bearing).

| N papers | R0 question-unit bearing | R3 question-unit bearing | R0 fact | R3 fact | R3 hit@10 | R3-R0 |
|---|---|---|---|---|---|---|
| 1 | 0.5652 | 0.6868 | 0.5486 | 0.6546 | 0.8692 | +0.1216 |
| 4 | 0.4006 | 0.5524 | 0.3960 | 0.5250 | 0.7295 | +0.1518 |
| 16 | 0.2660 | 0.4241 | 0.2637 | 0.4008 | 0.5735 | +0.1581 |
| 24 | 0.2366 | 0.3864 | 0.2339 | 0.3696 | 0.5277 | +0.1498 |
| 64 | 0.1856 | 0.3241 | 0.1834 | 0.3012 | 0.4472 | +0.1385 |
| 207 | 0.1344 | 0.2536 | 0.1283 | 0.2304 | 0.3592 | +0.1192 |
| 414 | 0.1060 | 0.2159 | 0.1024 | 0.1951 | 0.3082 | +0.1099 |

Stated prediction holds: bearing non-increasing in N at
both rungs. Corpus scale drives the low global absolute
level; the R3 advantage persists at every scale. HOLD
(24 papers, global) remains a separate point because its
question style differs. CIs (paper-cluster bootstrap
10000) in reports/A5-summary.json.
