# A4.1 Headroom diagnostics

Addendum A4 v2 (7b231b3), committed before any A4 result.
Recompute + no-rerank deep retrieval only. No generation.
Stopped after A4.1 for Claude review; A4.2-A4.6 not run.

Definitions: hit@10 = fraction of questions with at least one
bearing fact in the sealed top-10. MRR = question-level
reciprocal rank of the first bearing chunk (fact-level S3 MRR
also in summary). Oracle@10 = greedy cover over all chunks
bearing at least one fact, at most 10 chunks; a lower bound on
the oracle ceiling. Pools: R0/R1 dense depth 100; R2/R3 dense
and BM25 depth 100 fused by RRF k=60, top 25/50/100, no
reranking. Reranker loss@25 = pool25 bearing fact rate minus
top10 bearing fact rate (S3 fact-level definition). Note the
deep-fused top-25 differs slightly from the sealed pool-25
(dense/BM25 depth 25): QASPER R3 deep 0.2428 vs sealed 0.2405;
HOLD R3 deep 0.9529 vs sealed 0.9765. Both are in the summary.

Verification: recomputed top-10 bearing hits match sealed
exactly. QASPER R0-R3: 403/481/610/768 of 3,937 facts.
HOLD: 53/62/71/77 of 85 facts. Fact-level top10 rate differs
from question-unit bearing (QASPER R3 0.1951 fact-level vs
0.2159 question-unit) because questions carry unequal fact
counts.

## QASPER (1,353 questions, 3,937 facts)

| Rung | hit@10 | MRR | oracle@10 | pool@25 | pool@50 | pool@100 | loss@25 |
|---|---|---|---|---|---|---|---|
| R0 | 0.1833 | 0.0844 | 0.7648 | 0.1491 | 0.1958 | 0.2441 | 0.0467 |
| R1 | 0.2136 | 0.1212 | 0.7648 | 0.1491 | 0.1958 | 0.2441 | 0.0269 |
| R2 | 0.2720 | 0.1416 | 0.7648 | 0.1915 | 0.2423 | 0.2951 | 0.0366 |
| R3 | 0.3082 | 0.1701 | 0.8484 | 0.2428 | 0.2911 | 0.3447 | 0.0478 |

## HOLD (84 questions, 85 facts)

| Rung | hit@10 | MRR | oracle@10 | pool@25 | pool@50 | pool@100 | loss@25 |
|---|---|---|---|---|---|---|---|
| R0 | 0.6190 | 0.2613 | 0.9176 | 0.7882 | 0.8353 | 0.8824 | 0.1647 |
| R1 | 0.7262 | 0.4741 | 0.9176 | 0.7882 | 0.8353 | 0.8824 | 0.0588 |
| R2 | 0.8333 | 0.5445 | 0.9176 | 0.8941 | 0.9176 | 0.9176 | 0.0588 |
| R3 | 0.9048 | 0.6511 | 1.0000 | 0.9529 | 1.0000 | 1.0000 | 0.0471 |

## R10 trigger (formal outcome)

Rule: QASPER R3 pool@100 - pool@25 >= 0.06 AND reranker
loss@25 >= 0.06. Observed: pool gain 0.3447 - 0.2428 =
0.1019 (passes); reranker loss@25 = 0.0478 (fails; sealed-pool
loss 0.0455 also fails). Trigger does not fire.
**Formal outcome: capped by diagnostics: no run.** R10 was
not run. The pool contains more bearing facts at depth 100,
but the reranker already converts most of pool@25 into
top-10, so the pre-registered condition for a deeper-pool
lever is not met.

## Reading

The oracle ceiling is far above achieved bearing on QASPER
(R3 oracle@10 0.8484 vs top10 fact rate 0.1951): chunking
permits far more than retrieval finds. On HOLD R3 the oracle
is 1.0000 and achieved 0.9059, so headroom there is small.
Summary: reports/A4-1-summary.json (ledger-hashed).
Runner: scripts/run_a4_1_headroom.py.

Claims-rule note: oracle mentions in this report are coverability bounds; pool@100 = 0.345.
