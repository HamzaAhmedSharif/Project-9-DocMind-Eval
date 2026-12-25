# Figures — captions, definitions, sources

All three figures are generated deterministically by
`scripts/make_figures_p9.py` (stdlib only, Okabe-Ito palette).
Regenerating reproduces the SVGs byte for byte. Every number is a
sealed result; the script header names the source file for each
series. Nothing in these figures is a new measurement.

Definitions used throughout: **presence** = the answer text appears
somewhere in the retrieved top-10 context; **bearing** = the whole
evidence sentence sits inside one retrieved chunk; **answered** =
the generator output contains the answer under the frozen scorer
(HOLD) or span-token recall at least 0.8 (QASPER HY5c).
R1 is the inherited Project 7 baseline (dense + rerank); R3 adds
hybrid BM25/RRF and sentence-aligned chunking. Reranking is
credited to Project 7, never re-claimed here.

## Figure 1 — funnel (`figure-funnel.svg`)

![Funnel figure](figure-funnel.svg)

HOLD (85 facts): presence 76/85 at R1 and 82/85 at R3; bearing
62/85 and 77/85; answered by the fine-tuned 3B 58/85 and 63/85
(base arm on identical contexts: 66/85 and 69/85). QASPER
reachable subset (885 questions, question-unit rates): presence
0.261 at R1 and 0.351 at R3; bearing 0.182 and 0.288. The
presence-minus-bearing gap at R1 is 0.0791 with fragment 32 and
spurious 38 present-not-bearing cases; at R3 it is 0.0633 with
fragment 13 and spurious 43 (reachable-only correction, A6.2; the
original 0.0785 / 0.0639 values are superseded). QASPER answered
is not plotted per rung because HY5c pools R1+R3 pairs; see
Figure 3, panel C. Sources: `reports/E5-answerability.md`,
`reports/A6-corrections.md`.

Alt text: four funnels. HOLD bearing rises from 62/85 (R1) to
77/85 (R3) while fine-tuned answered rises only 58/85 to 63/85;
QASPER bearing rises from 0.182 to 0.288.

## Figure 2 — corpus scale (`figure-scale.svg`)

![Scale figure](figure-scale.svg)

Question-unit bearing against searchable corpus size N on QASPER
(descriptive, Addendum A5; no verdict, no selection). Sealed
partition (seed 20261211): R3 falls from 0.6868 at N=1 to 0.2159
at N=414; R0 falls from 0.5652 to 0.1060; whiskers are the sealed
95% paper-cluster bootstrap CIs. Open diamonds are the A6.6
robustness means over seeds 20261212-15, with min-max whiskers:

| N | R0 mean (min-max) | R3 mean (min-max) |
|---|---|---|
| 4 | 0.4005 (0.3949-0.4071) | 0.5532 (0.5500-0.5552) |
| 24 | 0.2411 (0.2351-0.2457) | 0.3891 (0.3826-0.3919) |
| 64 | 0.1857 (0.1848-0.1864) | 0.3203 (0.3149-0.3246) |
| 207 | 0.1344 (0.1316-0.1369) | 0.2510 (0.2464-0.2535) |

Including the sealed partition as a fifth partition, the
five-partition means are R3 0.5530 (N=4), 0.3885 (N=24), 0.3210
(N=64), 0.2515 (N=207); R0 0.4005, 0.2402, 0.1857, 0.1344.
The R3 advantage persists at every scale while the absolute level
is driven by corpus size. HOLD (24 papers, different question
style) is a separate point and is not plotted on this curve.
Sources: `reports/A5-summary.json`, `reports/A6-6-summary.json`,
`reports/A6-6-scale-robustness.md`.

Alt text: two falling curves on a log-N axis; R3 stays above R0
at every N, and the four-seed means sit on the sealed curve.

## Figure 3 — taxonomy (`figure-taxonomy.svg`)

![Taxonomy figure](figure-taxonomy.svg)

Separate panels, separate scales. Panel A: QASPER reachable
present-not-bearing cases split into fragment (answer span inside
a chunk overlapping the evidence sentence) and spurious (span
present elsewhere, evidence sentence not whole): R1 fragment 32,
spurious 38; R3 fragment 13, spurious 43. Panel B: the same
split on HOLD facts: R1 fragment 6, spurious 8; R3 fragment 0,
spurious 5. Panel C: HY5c answered rate by evidence group,
pooled R1+R3 pairs, base llama3.2:3b primary arm: bearing 0.637
(265/416), fragment 0.533 (24/45), spurious 0.568 (46/81),
neither 0.033 (40/1228). Black ticks are qwen3:8b, exploratory
only and never a verdict (0.627, 0.489, 0.506, 0.026). Bearing
minus present-not-bearing is 0.0815, 95% CI [-0.0206, 0.1842],
against a 0.15 floor: **HY5c is inconclusive**, reported at the
same prominence as confirmed results. The title follows the
pre-registered A8.3 rule: *Where RAG Loses the Answer*.
Sources: `reports/A6-corrections.md`, `reports/A4-4-hy5c.md`.

Alt text: spurious cases dominate present-not-bearing at R3 on
both sets; answered rates for fragment and spurious groups sit
below bearing but far above neither, with wide uncertainty.
