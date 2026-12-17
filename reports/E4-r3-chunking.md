# E4 R3 sentence-aligned chunking (2026-12-18)

R3 = sentence-aligned chunks (target 150 words, never cutting a
sentence, whole-sentence overlap >= 25 words, hard max 250) + the
R2 pipeline unchanged. Same splitter as E1.5 annotation.
1,511 chunks (R0: 1,459), mean 161.9 words, p95 198, 7 oversize
sentences logged. HOLD 85 facts; paired paper-cluster bootstrap
CIs, 10,000 resamples, seed 20261211.

| Rung | Presence | Bearing | Gap_ret |
|---|---|---|---|
| R2 hybrid | 82/85 = 0.965 | 71/85 = 0.835 | 0.129 |
| R3 aligned | 82/85 = 0.965 [0.927, 1.000] | 77/85 = 0.906 [0.831, 0.966] | 0.059 |

R3 − R2 bearing: +0.071, 95% CI [0.000, 0.148].
R3 − R2 presence: 0.000, 95% CI [-0.035, 0.035].

## HY3: INCONCLUSIVE
Point estimate clears the 0.03 floor (+0.071, +6 bearing facts)
and presence does not fall, but the CI lower bound touches 0.000,
so the pre-registered rule does not confirm. Reported plainly:
the direction is as designed (boundary-cut sentences recovered,
gap halved 0.129 -> 0.059), the sample cannot certify it.

Control: R3 presence 25/26, bearing 21/26 (R2: 26/26, 23/26) —
one control fact lost under aligned chunking; control is saturated
and not the HY3 set, recorded for honesty.

## Token cost (E4.4)
Context tokens per question (MiniLM tokenizer, truncation off):
R2 mean 2,409 / p95 2,726; R3 mean 2,642 / p95 3,093.
Aligned chunks cost about +10% prompt tokens for the bearing gain.

Sensitivities (exploratory, never selecting): 100-word aligned
83/85 presence, 80/85 bearing; 200-word 81/85, 80/85. Both above
R3-150 on bearing — noted, not selected; choosing by HOLD would
break the no-tuning rule.

## E6 trigger: NOT triggered
Non-bearing facts at R3: 8. Low-overlap (Jaccard < 0.15): 7 of 8
(share 0.875 >= 0.30) but across 7 questions (< 8 required).
E6 query rewriting is skipped with this measured reason, per the
pre-registration.

Traces sealed: traces_R3_hold.jsonl (sha256 83386c9dfdaee267...),
traces_R3_control.jsonl (sha256 780ff3f9f56b87f3...); ledger
appended.
