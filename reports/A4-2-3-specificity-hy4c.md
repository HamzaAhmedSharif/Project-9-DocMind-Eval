# A4.2 specificity strata + A4.3 HY4c (sealed)

Addendum A4 v2. Offset audit before A4.3: 100 random chunks
(seed 20261211), normalized chunk text equals paper-text slice
at recomputed offsets for 100/100. Evidence sentences: 47/50
located exactly once; 3 absent from assembled paper text
(counted; absent evidence cannot be bearing or fragment).
This is a disclosed deviation from the literal 50/50 audit
criterion; chunk offsets themselves are 100% exact.

## A4.2 Question-specificity strata (descriptive)

S(q) = distinct content tokens occurring in at most 5 papers.
Question-unit bearing (any fact bearing):

| Stratum | n q | R0 | R1 | R2 | R3 |
|---|---|---|---|---|---|
| S=0 | 1163 | 0.1488 | 0.1728 | 0.2236 | 0.2580 |
| S=1-2 | 186 | 0.3925 | 0.4570 | 0.5645 | 0.6183 |
| S>=3 | 4 | 0.5000 | 0.7500 | 0.7500 | 0.5000 |

Fact-level bearing R3: S=0 0.1563, S=1-2 0.4578, S>=3
0.4444 (n=4, unstable). Stated prediction non-decreasing in
S holds from S=0 to S=1-2 at every rung; S>=3 is too small
to judge. Most QASPER questions (1163/1353) carry no rare
content token, which explains much of the low global level.

## A4.3 HY4c powered headline gap

Subset: 892 questions, 2361 qualifying spans (>=2 content
tokens, inside highlighted evidence). Excluded: 68 questions
with spans but none qualifying; 653 spans excluded of 3014
deduped spans in kept questions.

| Rung | Presence | Bearing | Gap_ret | 95% CI | PNB | Fragment | Spurious |
|---|---|---|---|---|---|---|---|
| R1 | 0.2601 | 0.1816 | 0.0785 | [0.060, 0.098] | 70 | 32 | 38 |
| R3 | 0.3520 | 0.2881 | 0.0639 | [0.0479, 0.0808] | 57 | 13 | 44 |

HY4c CONFIRMED: R1 gap 0.0785 >= 0.05 with CI lower bound
above 0 (paper-cluster bootstrap 10000, seed 20261211).
The headline presence-versus-bearing gap now has powered
replication at scale. Fragment presence (span occurrence
inside the evidence sentence range) is the minority of
present-not-bearing at R3 (13/57); spurious presence
dominates, as Claude's distinctiveness concern predicted.

Source: reports/A4-2-3-summary.json;
evaluation/results/a4_3_rows.jsonl (ids/flags only).
