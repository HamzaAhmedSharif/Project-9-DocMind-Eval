# A6 corrections (Addendum A6 f368815) — stop before A4.4

## A6.1 census
A1 evidence 3,937: locatable 3,577, ambiguous 23, absent 337
(float/table/figure marker 323, normalization 2, partial 6,
other 6). Qualifying span sentences 1,962: locatable 1,948,
ambiguous 7, absent 7. No matcher defect; absent evidence is
FLOAT selections outside assembled title+abstract+full_text.
Stop rule not triggered.

## A6.2 HY4c reachable-only — CONFIRMED
Reachable 885/892 questions.
R1 presence 0.261, bearing
0.1819, gap 0.0791
CI [0.0605, 0.0988], PNB 70
(fragment 32, spurious
38). R3 gap 0.0633
CI [0.0472, 0.0803], PNB 56
(fragment 13, spurious
43); unreachable PNB R1 0, R3 1.
Original gaps 0.0785/0.0639 superseded. Answer-string presence
overstates usable evidence by 6-8pp; under half is split
sentences (fragment/spurious split above).

## A6.3 strata corrected
Metric defect confirmed: A4.2 question_unit_bearing was
any-fact-bearing = hit@10. Corrected R3: S=0 n=1163 hit@10
0.258, question-unit bearing
0.1754, fact-level
0.1563; S=1-2 n=186 hit@10
0.6183, question-unit bearing
0.4652; S>=1 post hoc
n=190 hit@10 0.6158.
Full table in A6-summary.json.

## A6.5 oracle audit
Unanswerable oracle context empty (no key facts); abstention
reported R3 contexts only: FT 1/12, base 11/12. † SUPERSEDED
2026-12-24 (A7, banned matcher): corrected FT 11/12, base
5/12. See ERRATA.md. Oracle misses:
FT 12 (audited 10: omission 7, other 2, scorer miss 1), base 8
(audited 8: other 4, scorer miss 2, omission 2), qwen 5
(other 2, omission 2, scorer miss 1).

## A6.4 fragment/spurious
HOLD PNB fragment/spurious: R0 7/11, R1 6/8, R2 7/4, R3 0/5
(gap facts 18/14/11/5). QASPER fragment-only gap R1 0.0359
CI [0.0239, 0.0491], R3 0.0146 CI [0.0076, 0.0228]
(fragment/spurious split in A6.2 above).

A6.6 scale robustness: separate commit. A4.4 not run; stop for
Claude review.

Claims-rule note: oracle mentions in this report are coverability bounds; pool@100 = 0.345.
