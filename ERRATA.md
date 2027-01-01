# Errata

## 2027-01-02 — A12 result superseded

The A12 blind-classification result was superseded by 20/25 exact-label agreement and Cohen's kappa 0.738. The conclusion is unchanged: the loss categories are descriptive only, not human-validated, and no headline result depends on them.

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

## Incidents

- 2026-12-24 ledger truncation: seal commit e1fb42e truncated
  reports/ledger.jsonl; restored 54 rows from prior commit
  history in 0ff402e plus schema-2 entries; ledger_check
  clean after restore (verified again 2026-12-25, exit 0).
  Ledger writes now atomic (temp file, rename, post-write
  verify) in scripts/ledger_append.py.
- 2026-12-25 stalled A4.4 run: generation died silently at
  2720/3540 (~00:58), resumed from cache 01:44, completed.
  Cache key was arm/rung/qid only (no model digest, prompt
  hash or options) - disclosed; A9 cache key is
  sha256(model|prompt|options).
- 2026-12-24 qwen think-off: first qwen A4.4 arm ran
  think-on with empty responses; cache discarded, rerun
  think-off (14d8f16); base sealed cache unchanged. Both
  runs reported; rerun chosen for protocol match, not outcome.
- 2026-12-25 determinism miss: A4.4 determinism 14/20 under
  >=95% plan gate, run continued (missed stop, owned).
  A9.3 gate rerun 2026-12-25: 14/20 again, twice. A9.1
  outcome audit: answered-flag flips 0/200. A4.6 stopped
  at gate pending Claude ruling.
- 2026-12-25/26 A4.6 fallback (gate replaced after
  failure): run1 first died at base 300/1451 and was
  resumed 2026-12-25 17:53 CST from cache. Run1 generation
  then completed (4,353 generations, 1,451 per arm) but
  scoring crashed: get_answers_and_evidence was called
  with a path string and without the required
  text_evidence_only argument. Fixed to the official
  evaluator default, (parsed data, False) - text evidence
  only off; this affects Evidence F1 only, not Answer F1
  or the <=0.5pts reporting rule. Evaluator smoke after
  the fix: gold 1,451 questions. Resumed 2026-12-26 01:20
  CST; run1 scored from its cache (4,350 unique keys, one
  duplicate prompt per arm), run2 used a fresh cache. One
  GEN RETRY (HTTP 500) in run2 base recovered via the
  runner retry. The scheduled-task wrapper later reported
  Ready / -2147023829 while its python child kept running;
  monitored by PID and cache growth, no duplicate resume
  was started. FALLBACK DONE 2026-12-26 05:40 CST; all
  three arms reported (diffs 0.026 / 0.000 / 0.000 pts).
