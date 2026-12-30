# Pre-registration trail

How each measurement was registered before its result existed,
and where the verdict lives. This page is an index compiled from
the registration files themselves; it registers nothing new.
Dates and approvals below are copied from each file's header.
Commit hashes are listed only where a sealed report or the
repository log states them;
rows marked [VERIFY] need the hash filled in from the log at
release time rather than guessed here.

## Binding protocol

| Document | Date | Approval | Registered before | Verdict / outcome |
|---|---|---|---|---|
| `evaluation/PREREG.md` | 2026-12-16 | Locked before any HOLD result; seed 20261211 | HOLD ladder R0-R3, HY1-HY6, floors, bootstrap | HY1, HY2, HY4 confirmed; HY3, HY5 inconclusive; HY6 trigger did not fire (`reports/E2`-`E5`) |
| `evaluation/ADDENDUM-A1-QASPER.md` | 2026-12-21 | Hamza, 2026-12-21 | Any QASPER retrieval result | HY1b, HY3b confirmed; HY4b refuted at floor, definitional (`reports/S1-qasper-replication.md`) |
| `evaluation/ADDENDUM-A2-QUALITY.md` | 2026-12-21 | Hamza, 2026-12-21 | Any A2 result | HY7, HY8, HY9 refuted at floor (`reports/A2-quality-ladder.md`) |
| `evaluation/ADDENDUM-A3-ARCHITECTURE.md` | 2026-12-21 | Hamza, 2026-12-21 | Any A3 result | HY10, HY11, HY12 refuted at floor (`reports/A3-architecture-ladder.md`) |
| `evaluation/ADDENDUM-A4-CLOSING.md` (v2) | 2026-12-23 | Hamza, 2026-12-24, Class C | Any A4 result; offset-recompute clause | A4.1-A4.6 sealed; HY4c confirmed, HY5c inconclusive; A4.6 reported under the A10.5 fallback (below) |
| `evaluation/ADDENDUM-A5-SCALE.md` | 2026-12-24 | Hamza, 2026-12-24, Class C | Any A5 result | Descriptive scale curve, no verdict (`reports/A5-scale-curve.md`) |
| `evaluation/ADDENDUM-A6-CORRECTIONS.md` | 2026-12-24 | Hamza, 2026-12-24, Class C | Any A6 result | Reachable-only HY4c confirmed; strata metric defect corrected; A6.6 robustness sealed (`reports/A6-corrections.md`, commit `f368815` per that report) |
| `evaluation/ADDENDUM-A7-MEASUREMENT-BUG.md` | 2026-12-24 | Hamza, 2026-12-24, Class C | Any P0 recompute | Abstention recomputed from sealed generations; originals superseded in `ERRATA.md`; no verdict changes |
| `evaluation/ADDENDUM-A8-CLARIFICATIONS.md` | 2026-12-24 | Hamza, 2026-12-24, Class C | Any A8 result; before A4.4 | Confusion matrices both sides; title rule A8.3; clean-tree rule for A6.6 (script commit `23459da` before rerun) |
| `evaluation/ADDENDUM-A9-NOISE-A46.md` | 2026-12-25 | Hamza, 2026-12-25, Class C | Any A9 / A4.6 result | Noise audit flips 0/200; determinism gate 14/20 failed twice, A4.6 stopped at gate (`reports/A9-noise-gate.md`) |
| `evaluation/ADDENDUM-A10-GATE-PROBES.md` | 2026-12-25 | Hamza, 2026-12-25, Class C | Any probe result; head `56890e5` | Probes 11/20 and 10/20 against a 19/20 bar; A4.6 ran under the pre-registered A10.5 fallback, all three arms reported (`reports/A4-6-perpaper.md`) |
| `evaluation/ADDENDUM-A11-LAST-ANALYSIS.md` | 2026-12-26 | Hamza, 2026-12-26, Class C | Any A11 result | Descriptive recompute of sealed A4.6, no verdict (`reports/A11-last-analysis.md`); experiments frozen after A11 |
| `evaluation/ADDENDUM-A12-BLIND.md` | 2026-12-31 | Hamza, 2026-12-31 | Any A12 label | Blind classification agreement 9/25, kappa 0.161; categories not human-validated (`reports/A12-blind-classification.md`) |

`docs/PREREGISTRATION.md` is a retired draft that never locked;
it is kept for history and must not be cited. The binding
protocol is `evaluation/PREREG.md` plus addenda A1-A12.

## Rules that bind every row

- Outcome vocabulary is three-valued: confirmed, refuted at the
  pre-registered floor, or inconclusive. Refuted and inconclusive
  results are reported at the same prominence as confirmed ones;
  refuted stays refuted.
- Changing a frozen input, hypothesis, floor, or seed is a
  Class C decision (Hamza). Addenda are append-only; original
  runs stay in every table, superseded values are marked, never
  deleted (see `ERRATA.md` for the A7 abstention correction and
  A6.2 for the reachable-only gap correction).
- Exploratory arms (qwen3:8b generation, sensitivities, the A5
  scale curve) are labelled exploratory or descriptive wherever
  they appear and never select a configuration or carry a verdict.
- Every run appends to `reports/ledger.jsonl`; sealed traces live
  in `evaluation/results/`.
- The title is decided by the pre-registered A8.3 rule, not
  chosen after the fact: HY5c inconclusive, so the title is
  *Where RAG Loses the Answer*.

## Closure

- A4.6 (per-paper retrieval + answer F1) sealed under the
  pre-registered A10.5 fallback after the determinism gate
  failed; all three arms are reported in
  `reports/A4-6-perpaper.md`.
- Blind gap classification (A12) completed 2026-12-31 with
  low agreement (9/25, kappa 0.161); the loss categories
  remain descriptive.
- [VERIFY] Fill in the registration commit hash for each addendum
  from the repository log at release time; do not backfill from
  memory.
