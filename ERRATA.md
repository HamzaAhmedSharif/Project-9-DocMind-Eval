# Errata

## 2026-12-24 — Abstention numbers corrected (Addendum A7)

The abstention numbers first published in E5, A4.5 and A6.5
were computed with the banned P7 negation-phrase matcher
instead of the pre-registered P8 corrected primary rule.
Recomputed from the same sealed generations (no regeneration)
with the vendored rule (commit a6cd01a, before recompute),
the FT-vs-base abstention contrast **reverses direction**:

| Surface | Superseded (banned matcher) † | Corrected (P8 primary rule) |
|---|---|---|
| E5 FT, HOLD absent, R0-R3 | 1/12 at every rung † | **11/12 at every rung** |
| E5 FT, control absent | 0/4 † | **4/4** |
| E5 base, HOLD absent | 9/12 (R1), 11/12 (R3) † | **4/12 (R1), 5/12 (R3)** |
| E5 base, control absent | 4/4 † | **3/4** |
| A4.5 absent (gold-evidence context) | FT 0/12, base 10/12, qwen 10/12 † | **FT 11/12, base 9/12, qwen 9/12** |
| A6.5 R3 contexts | FT 1/12, base 11/12 † | **FT 11/12, base 5/12** |

The fine-tuned generator abstains on absent questions far
more than the base model (it emits the exact standard refusal
sentence on 11/12), not almost never as first reported; the
sentence "FT abstention collapses to 0/12" in A4.5 is
withdrawn. The old matcher missed the exact refusal sentence
and counted negation phrases inside substantive base answers
as refusals. No pre-registered hypothesis verdict changes:
abstention was descriptive, and answered/bleed, presence,
bearing and all HY verdicts do not use this rule (census in
reports/AUDIT-DEEPSEEK-VERIFICATION.md). Original numbers are
kept in place marked † superseded; corrected values are in
docs/FACTS.md, the summary JSONs, and
reports/A7-abstention-recompute.json
(scripts/recompute_abstention_a7.py).
