# E5 answerability (2026-12-18)

792 generations sealed (sha256 623df6dfed95db12...): FT docmind-ft
q8_0 at R0-R3, base llama3.2:3b-instruct-q8_0 at R1+R3 (best
bearing rung), closed-book base probe. HOLD 96 + control 20
questions (plan said 16 control; the frozen set has 20 — 12 doc,
4 web, 4 absent — all generated, doc facts scored). Prompt p7-v3,
greedy, seed 20261211, num_predict 200 (closed-book 120),
num_ctx 8192, max prompt_eval_count 5,005 < 8,192-250.
Determinism 20/20 identical. Contexts verified against sealed
traces 84/84 on every rung before generating.

## HOLD, 85 facts

| Arm/rung | Presence | Bearing | Answered | Gap_ret | Gap_gen | Bleed |
|---|---|---|---|---|---|---|
| FT R0 | 71 | 53 | 58 | 0.212 | -0.059 | 1 |
| FT R1 | 76 | 62 | 58 | 0.165 | 0.047 | 1 |
| FT R2 | 82 | 71 | 63 | 0.129 | 0.094 | 0 |
| FT R3 | 82 | 77 | 63 | 0.059 | 0.165 | 1 |
| Base R1 | 76 | 62 | 66 | 0.165 | -0.047 | 0 |
| Base R3 | 82 | 77 | 69 | 0.059 | 0.094 | 1 |

Reading: retrieval gains do not fully convert. FT answered rises
only 58 -> 63 while bearing rises 53 -> 77; Gap_gen widens as
evidence improves — the generator becomes the bottleneck. The
base arm answers more than FT at both shared rungs (66 vs 58 at
R1; 69 vs 63 at R3) on identical contexts: the fine-tune does not
help answerability here, consistent with P8's refuted generator
hypotheses (exploratory comparison, not a pre-registered finding).

## Hypotheses
- **HY4 CONFIRMED**: Gap_ret at R1 = 0.165, CI [0.072, 0.265]
  (>= 0.05 floor, lower bound > 0). The presence-bearing gap is
  real on contamination-free papers.
- **HY2 CONFIRMED**: closed-book base coverage control 5/26 =
  0.192 vs HOLD 1/85 = 0.012, diff +0.181, CI [0.030, 0.335]
  (>= 0.10 floor). The Transformer paper is partly in memory;
  HOLD papers are not — contamination contrast as designed.
- **HY5 INCONCLUSIVE**: present-not-bearing at R1 = 14 facts
  (< 15), so pooled R0-R3 per rule: answered rate bearing 0.795
  (n=263 fact-rungs) vs present-not-bearing 0.625 (n=48), diff
  +0.170, CI [-0.058, 0.427]. Direction as predicted, CI too wide.

## Abstention (absent questions, corrected rule)
FT: HOLD 1/12 and control 0/4 at every rung — the fine-tune
almost never abstains. Base: HOLD 9/12 (R1), 11/12 (R3), control
4/4 both. This is the sharpest FT-vs-base contrast in E5 and
matches P6/P7's corrected abstention history. † SUPERSEDED
2026-12-24 (A7): those values used the banned P7 matcher.
Corrected with the P8 primary rule from the same sealed
generations: FT HOLD 11/12 and control 4/4 at every rung;
base HOLD 4/12 (R1), 5/12 (R3), control 3/4. The contrast
reverses: the fine-tune abstains far more than base. See
ERRATA.md.

## Control answered (26 doc facts)
FT R0 19/26, R1 24/26, R2 23/26, R3 18/26; base R1 25/26,
R3 23/26. Control is saturated/contaminated (HY2); reported for
completeness, not as a finding.

Remaining in E5: RAGAS capped sample (24 q, qwen3:8b judge,
kappa drop rule) and Hamza's blind gap classification sheet.
