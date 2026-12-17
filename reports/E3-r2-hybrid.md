# E3 R2 hybrid (2026-12-18)

R2 = dense top-25 + BM25 top-25 (Okapi k1=1.5, b=0.75, lowercase
[a-z0-9]+, fixed stopwords, no stemming), RRF k=60 equal weights,
ties by dense rank, top-25 pool, batch-1 rerank, top-10.
HOLD 84 answerable questions / 85 facts; paired paper-cluster
bootstrap CIs, 10,000 resamples, seed 20261211.

| Rung | Presence | Bearing | Gap_ret |
|---|---|---|---|
| R1 (P7.3) | 76/85 = 0.894 | 62/85 = 0.729 | 0.165 |
| R2 hybrid | 82/85 = 0.965 [0.926, 1.000] | 71/85 = 0.835 [0.756, 0.910] | 0.129 |

R2 − R1 bearing: +0.106, 95% CI [0.051, 0.157].

## HY1: CONFIRMED
Pre-registered rule: confirmed if CI lower bound > 0 and point
estimate >= 0.03. Both hold (0.051 > 0; 0.106 >= 0.03). Hybrid
first stage improves bearing recall@10 over R1 by at least the
0.03 floor on HOLD. The gain (+9 bearing facts, +6 presence)
exceeds the E2 power note's MDE (~0.11 point scale), which is why
a design expected to land inconclusive resolved.

Control: R2 presence 26/26 (saturated, as at R1), bearing 23/26.
Sensitivities (exploratory, never selecting): RRF k=20 and k=100
both 82/85 presence, 71/85 bearing — identical to k=60.

Traces sealed: evaluation/results/traces_R2_hold.jsonl
(sha256 ea54e04ea7e07a5c...), traces_R2_control.jsonl
(sha256 390bbbe9b563db1f...); ledger appended.
