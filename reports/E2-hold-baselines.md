# E2 HOLD baselines (2026-12-18) + E1 audit record

## E1 audit gate: PASS 18/20
Hamza marked 2026-12-17 (delegated the call; Sol recorded the honest
mark). Items 4 (h49#0) and 13 (h88#0) wrong: their evidence "sentence"
is a whole bulleted contributions list — the fact is inside, but a
list-sized sentence makes bearing easier to satisfy for those two
facts. Caveat recorded; no re-annotation (re-annotating after seeing
structure would be worse). Other 18 right.

## HOLD baselines (84 answerable questions, 85 facts)
Runner: dense MiniLM top-10 (R0); dense top-25 -> ORT int8 reranker
batch size 1 -> top-10 (R1). Question embeddings via transformers
(fastembed cache had been cleaned; verified cosine 1.000000 against
stored fastembed chunk vectors on 8 chunks before use).
CIs: paired paper-cluster bootstrap, 10,000 resamples, seed 20261211.

| Rung | Presence | Bearing | Gap_ret |
|---|---|---|---|
| R0 dense | 71/85 = 0.835 [0.758, 0.908] | 53/85 = 0.624 [0.511, 0.738] | 0.212 |
| R1 +rerank (P7.3) | 76/85 = 0.894 [0.832, 0.952] | 62/85 = 0.729 [0.614, 0.842] | 0.165 |

Batching agreement (batch-1 vs P7.3 sub-batching, top-10 overlap):
0.975. Bearing discordance R0 vs R1: 0.153.
Traces sealed: evaluation/results/traces_R0_hold.jsonl
(sha256 c8af7a97403ca8b8...), traces_R1_hold.jsonl
(sha256 388ca097ce813e92...); ledger lines appended.

Reading: reranking lifts both presence (+5 facts) and bearing
(+9 facts) on HOLD; the presence-bearing gap remains large at both
rungs (0.21 / 0.16) — the headline phenomenon is present in the
baselines. R1-R0 is credited to P7.3, not P9.

## Power note
Observed bearing discordance 15.3% sits at the pre-registered
simulation's 15% row: minimum detectable effect about 0.11 recall
for paired rung comparisons. R2/R3 gains below that will land
"inconclusive" by the three-valued rule — expected, and stated
up front in the plan.

## Generation pace probe (E2.6, 2026-12-18)
10 R1-context prompts through docmind-ft (Ollama): mean 1.99 s/gen
(range 1.65-2.29 with warm model; first-ever load 10.15 s in an
aborted first attempt). E5 estimate: 768 generations x 1.99 s =
about 0.42 h â€” far under the 6 h budget, no cuts from plan 2.7.
