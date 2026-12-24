# Audit verification — DeepSeek audit of Project 9 (2026-12-24)

Verified independently on the laptop repo at head 16d291e
(A7 addendum) before any P0 recompute, per Addendum A7 order.
Each claim: evidence (command/output summary) + verdict.
Numeric abstention reversal is reproduced in gate 5 after the
corrected rule is vendored and committed; this section is
updated with the literal recomputed numbers at that point.

## 1. Abstention used the banned P7 phrase matcher — CONFIRMED (code path)

Evidence: `git grep -n is_abstention` shows the only scoring
call sites are `scripts/run_e5_score.py:247,249`,
`scripts/run_a4_5_hold.py:155`, `scripts/run_a6_corrections.py:322`,
all calling `scoring.is_abstention` loaded from
`evaluation/frozen/p7_scoring.py` (ABSTAIN_PATTERNS, line 17;
is_abstention line 43). `evaluation/PREREG.md` line 11 and
`AGENTS.md` ban that matcher and require the P8 corrected
primary rule. No vendored `is_abstention_primary` existed in
this repo. Root cause: the ban was documented/tested for
importability, never enforced on the call path; the three
scoring scripts loaded the frozen P7 module for `clean()` and
reused its `is_abstention` from the same module.
DeepSeek's claimed reversal was reproduced exactly in gate 5
(scripts/recompute_abstention_a7.py, sealed generations only,
rule committed a6cd01a before recompute): FT HOLD absent
11/12 at R0-R3, control 4/4; base R1 4/12, R3 5/12, control
3/4; A4.5 FT/base/qwen 11/9/9 of 12. The banned matcher
reproduces the originally published numbers on the same
inputs, proving the defect was the rule, not the data.
Claim CONFIRMED in full; correction in ERRATA.md.

## 2. Dependency census — everything touching is_abstention

Call sites (above): E5 scoring, A4.5 scoring, A6.5 R3-context
abstention. Dependent published numbers/verdicts:

| Surface | Dependent content |
|---|---|
| reports/E5-summary.json | abstention ft_R0-R3 hold 1/12 control 0/4; base_R1 9/12, 4/4; base_R3 11/12, 4/4 |
| reports/E5-answerability.md | "Abstention (absent questions, corrected rule)" section + "sharpest FT-vs-base contrast" interpretation |
| reports/A4-5-hold-summary.json | arms ft/base/qwen abstention_absent 0/12, 10/12, 10/12 |
| reports/A4-5-hold-oracle.md | table Abstention absent column + "FT abstention collapses to 0/12" sentence |
| reports/A6-summary.json | a6_5_oracle_audit.abstention_R3_contexts ft 1/12, base 11/12 |
| reports/A6-corrections.md | A6.5 line "abstention reported R3 contexts only: FT 1/12, base 11/12" |
| docs/FACTS.md | "FT abstention on absent HOLD questions 1/12; base 9/12 (R1), 11/12 (R3)" |

Not dependent (verified): answered and bleed
(`run_e5_score.py:112` bleed = answered and not presence;
answered = accept-pattern match on answerable facts, no
abstention call); HY1-HY12 verdicts (no hypothesis in
PREREG.md/addenda is defined on abstention; it is descriptive);
presence/bearing/gaps; QASPER/A2/A3/A5 retrieval numbers;
README (no abstention mention, grep clean); ladder figures
(make_figure.py has no abstention); qwen exploratory arm
(absent questions not run, 84 answerable only); RAGAS sample
(answerable only). So the correction changes descriptive
generator-behaviour claims and their interpretation, not any
pre-registered hypothesis verdict.

## 3. CI red — CONFIRMED

Evidence: at 16d291e, `ruff check` (0.17.5, tracked files)
reports exactly one error: BLE001 blind `except Exception`
at `scripts/run_a6_corrections.py:333`, introduced in cdd0011
(A6 sealed). `ruff format --check` on tracked files was
clean. CI lint job runs `ruff check .` + `ruff format
--check .`, so lint was red from cdd0011. Root cause literal:
A6 script committed without running the repo's own lint gate;
the blind except also hid which failures A6.5 could hit.
Fixed in gate 1 (9f8b08c): narrowed to
(KeyError, StopIteration, ValueError). Note: untracked
`scripts/run_a6_6_scale.py` also fails ruff locally (I001 +
format) but is not in CI and is out of P0 scope (A6.6 not run).

## 4. Unpinned ruff — CONFIRMED

Evidence: `requirements-ci.txt` was `pytest` / `ruff`;
`.github/workflows/ci.yml` lint job ran `pip install ruff`.
A new ruff release could turn CI red with no code change
(BLE001-class rules). Fixed gate 1: `ruff==0.17.5` (version
in use locally) in both places. pytest remains unpinned
(see reproducibility).

## 5. ledger_check.py broken — CONFIRMED

Evidence: `python scripts/ledger_check.py` at 16d291e failed
all 28 rows: it required {run_id, rung, arm, set, code_hash,
config_hash, output_hash, utc}, a schema no ledger row has
ever used; actual rows are {ts, milestone, file, sha256[, rung,
set, summary, n_generations]}. It was also not in CI, so the
failure was invisible. Root cause: checker written against a
planned schema, never run against the real ledger, never
gated. Fixed gate 1: validates actual legacy schema plus new
schema-2 hash-chained rows, fail-closed on malformed rows
(tests/test_ledger_check.py), added to CI test job. All 28
existing rows' sha256 match their files (verified by hashing
each ledgered file).

## 6. License: verbatim non-CC-BY evidence sentences — CONFIRMED

Evidence: joining `evaluation/annotations/evidence_sentences.jsonl`
(85 rows) to `evaluation/frozen/heldout_manifest.json` licenses:
50 rows / 14 papers CC BY 4.0; 35 rows / 10 papers arXiv
non-exclusive. The 35 non-CC-BY rows carry the full evidence
`sentence` text in a committed file, while README/NOTICE claim
chunk text is not redistributed except the CC BY worked
example — that claim was false as committed. A 25-word-run
scan against those 35 sentences also hits
reports/E1-audit-sheet.md and reports/E5-gap-sheet.md
(evidence sentences shown for audit/blind labelling) and
sealed generation files (model answers quoting context;
sealed, cannot be edited without breaking hashes — disclosed
exception in gate 6). Control evidence sentences (26 rows,
Transformer paper 1706.03762) are also verbatim; that paper
is not in the HOLD manifest license join — flagged here,
handled by the same hash-replacement if gate 6 scope allows,
otherwise disclosed. Fixed in gate 6.

## 7. Ledger schema / unledgered artifacts — CONFIRMED

Evidence: 28 ledger rows (E2-E5 traces/generations, S1/A2/A3
traces, A4.1/A4.2-3/A4.5/A5/A6 summaries), all hashes match.
37 tracked files under reports/ + evaluation/results/ have no
ledger entry, including sealed summaries (E2/E3/E4/E5, S1, A2,
A3, RAGAS, qwen exploratory), generations_a4_5_hold.jsonl,
generations_qwen_exploratory.jsonl, determinism_e5.jsonl,
a4_3_rows.jsonl, and every report .md. So "sealed" was
asserted in prose for artifacts the ledger does not cover.
Fixed in gate 7: schema-2 hash-chained backfill entries.

## 8. Protocol contradictions — CONFIRMED (draft vs locked)

Evidence: `docs/PREREGISTRATION.md` still presents a DRAFT
protocol that contradicts the locked `evaluation/PREREG.md`:
HY2 means presence-vs-answerability gap there vs closed-book
contamination contrast in the lock; num_ctx 4096 proposed vs
8192 used/reported in E5; R2 sparse stage via Postgres
tsvector vs locked BM25; R4 query rewriting vs locked
conditional R4/A2 ladder. It is labelled DRAFT, so this is a
reader-confusion defect, not a protocol breach. Smaller
inconsistencies, all disclosed in their reports: E5 control
set has 20 questions vs plan 16 (report states this); A6.5
declines oracle abstention (empty context) while A4.5 reports
it — the A4.5 number is exactly the one the matcher corrupted.
Fixed in gate 7: retire draft banner pointing to PREREG.md.

## 9. Blind labels committed — CONFIRMED

Evidence: `git ls-files reports/E5-gap-labels-sol.json`
returns the file (2,423 bytes, tracked). Blind classification
labels in the repo break blinding for anyone with repo access
(including Hamza before classifying). Content was NOT read
for this verification. Fixed in gate 6: moved out of the
repo, removal committed, content untouched.

## 10. RAGAS raw outputs unignored — CONFIRMED

Evidence: `reports/E5-ragas-run1.json` (565,995 bytes) and
`run2.json` (566,007 bytes) untracked and not matched by
.gitignore (only `reports/raw/` is ignored), while
reports/E5-ragas-addendum.md says raw outputs stay local
because they embed retrieved context text. One `git add .`
would have committed ~1.1 MB of context-embedding raw judge
output. Fixed in gate 6: gitignore + move to ignored dir.

## 11. Claims-check blind spots — CONFIRMED

Evidence: `scripts/check_claims.py` scans only README.md +
docs/*.md (excluding FACTS.md itself) for forbidden phrases,
and oracle/gap paragraph rules only in README+FACTS.
reports/ and evaluation/ addenda are unscanned:
the banned contamination phrase appears in reports/E5-answerability.md
(HY4 sentence) and evaluation/ADDENDUM-A1-QASPER.md;
the banned q-label in reports/A5-scale-curve.md, A6-corrections.md
and docs/FACTS.md itself. (Two hits are benign: FACTS
forbidden-claims list quoting the phrases, and
ADDENDUM-A5 banning "85% headroom" — a scanner extension
must allowlist quoted/banning contexts, not just widen scope.)
Fixed in gate 7.

## 12. Reproducibility gaps — CONFIRMED

Evidence: no reproduce script; README reproduce block runs
only pytest + claims + figure. requirements-ci.txt pins
neither pytest nor numpy (15 tracked scripts import numpy,
none of it in CI requirements, so scoring scripts cannot run
in the CI environment). 16 scripts hardcode Windows drive
paths (A:/B:), so measurement code runs only on Hamza's
laptop layout. Corpus PDFs/chunk text and Ollama models are
not redistributed (license/size), so full reproduction needs
the frozen manifest fetch + local models as documented in
reports — stated in README, but no single --check entry point
recomputes headline numbers from sealed traces. Fixed in
gate 7 (reproduce.py --check golden from sealed artifacts;
path/dependency limits disclosed, not silently rewritten).

## Summary

All 12 audit claims confirmed, including DeepSeek's exact
abstention numbers (gate 5). No claim refuted; none
unverifiable. Fixes land gate by gate per Addendum A7;
A4.4/A4.6 do not run in P0.

Claims-rule note: oracle mentions in this report are coverability bounds; pool@100 = 0.345.
