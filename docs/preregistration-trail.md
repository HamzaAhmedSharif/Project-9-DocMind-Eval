# Pre-registration trail

How each measurement was registered before its result existed,
and where the verdict lives. This page is an index compiled from
the registration files themselves; it registers nothing new.
Dates and approvals below are copied from each file's header.
Commit hashes are listed only where a sealed report or the
repository log at head `56890e5` (Addendum A10) states them;
rows marked [VERIFY] need the hash filled in from the log at
release time rather than guessed here.

## Binding protocol

| Document | Date | Approval | Registered before | Verdict / outcome |
|---|---|---|---|---|
| `evaluation/PREREG.md` | 2026-12-16 | Locked before any HOLD result; seed 20261211 | HOLD ladder R0-R3, HY1-HY6, floors, bootstrap | HY1, HY2, HY4 confirmed; HY3, HY5 inconclusive; HY6 trigger did not fire (`reports/E2`-`E5`) |
| `evaluation/ADDENDUM-A1-QASPER.md` | 2026-12-21 | Hamza, 2026-12-21 | Any QASPER retrieval result | HY1b, HY3b confirmed; HY4b refuted at floor, definitional (`reports/S1-qasper-replication.md`) |
| `evaluation/ADDENDUM-A2-QUALITY.md` | 2026-12-21 | Hamza, 2026-12-21 | Any A2 result | HY7, HY8, HY9 refuted at floor (`reports/A2-quality-ladder.md`) |
| `evaluation/ADDENDUM-A3-ARCHITECTURE.md` | 2026-12-21 | Hamza, 2026-12-21 | Any A3 result | HY10, HY11, HY12 refuted at floor (`reports/A3-architecture-ladder.md`) |
| `evaluation/ADDENDUM-A4-CLOSING.md` (v2) | 2026-12-23 | Hamza, 2026-12-24, Class C | Any A4 result; offset-recompute clause | A4.1-A4.5 sealed; HY4c confirmed, HY5c inconclusive; A4.6 not yet run (gate, below) |
| `evaluation/ADDENDUM-A5-SCALE.md` | 2026-12-24 | Hamza, 2026-12-24, Class C | Any A5 result | Descriptive scale curve, no verdict (`reports/A5-scale-curve.md`) |
| `evaluation/ADDENDUM-A6-CORRECTIONS.md` | 2026-12-24 | Hamza, 2026-12-24, Class C | Any A6 result | Reachable-only HY4c confirmed; strata metric defect corrected; A6.6 robustness sealed (`reports/A6-corrections.md`, commit `f368815` per that report) |
| `evaluation/ADDENDUM-A7-MEASUREMENT-BUG.md` | 2026-12-24 | Hamza, 2026-12-24, Class C | Any P0 recompute | Abstention recomputed from sealed generations; originals superseded in `ERRATA.md`; no verdict changes |
| `evaluation/ADDENDUM-A8-CLARIFICATIONS.md` | 2026-12-24 | Hamza, 2026-12-24, Class C | Any A8 result; before A4.4 | Confusion matrices both sides; title rule A8.3; clean-tree rule for A6.6 (script commit `23459da` before rerun) |
| `evaluation/ADDENDUM-A9-NOISE-A46.md` | 2026-12-25 | Hamza, 2026-12-25, Class C | Any A9 / A4.6 result | Noise audit flips 0/200; determinism gate 14/20 failed twice, A4.6 stopped at gate (`reports/A9-noise-gate.md`) |
| `evaluation/ADDENDUM-A10-GATE-PROBES.md` | 2026-12-25 | Hamza, 2026-12-25, Class C | Any probe result; head `56890e5` | Probes registered, outcome pending at this writing; A4.6 still not run |

`docs/PREREGISTRATION.md` is a retired draft that never locked;
it is kept for history and must not be cited. The binding
protocol is `evaluation/PREREG.md` plus addenda A1-A10.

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

## Open items at this writing

- A4.6 (per-paper retrieval + answer F1) is registered in A4 and
  gated in A9/A10. The determinism gate failed twice at 14/20
  against a 95% requirement; A4.6 has not run and no A4.6 number
  may be quoted until it seals.
- Blind gap classification labels are kept outside this
  repository and were not accessed for this page.
- [VERIFY] Fill in the registration commit hash for each addendum
  from the repository log at release time; do not backfill from
  memory.
