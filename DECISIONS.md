# DECISIONS (append-only)

Entries are never edited or deleted. Corrections append a new
entry with a dagger (†) naming what it supersedes.

## 2026-12-03 — D0: new repo Project-9-DocMind-Eval

Chosen by Hamza (options widget, 2026-12-03 22:10 CST) over
extending the P7 repo. Rationale: P7's released v1.0.0 stays
untouchable; frozen inputs vendor in read-only; distinct
evaluation-project identity for reviewers. P7 patterns (chunking
parity, reranker component, scorer) are vendored copies with
provenance, as P8 vendored from P7.

## 2026-12-03 — E0 scaffold scope

Scaffold, frozen inputs, CI, claims check, and the
pre-registration DRAFT land before any measurement code.
Pre-registration binds only when Hamza confirms the lock; until
then docs/PREREGISTRATION.md carries DRAFT status and no run may
cite it as locked.

## D6 — Master plan confirmed with Sol amendments (2026-12-16)

Claude's P9 Master Plan v1.0 (proposal, relayed by Hamza 2026-12-16)
was verdicted claim-by-claim by Sol and **confirmed by Hamza**
("Confirm plan, Sol applies the amendments"). The plan binds with
these factual amendments, recorded here instead of a Claude v1.1:

1. E0 scaffold was already pushed with CI green on 2026-12-06
   (head 3b05feb, CI run 47623533651); the plan's Dec 12 target and
   repo-creation hands-on step are history.
2. D1 erratum was already issued 2026-12-03 (pushes verified
   2026-12-07); the plan's approval recommendation is moot.
3. Peking Master's is paused (2026-12-07); no Dec 25 pressure.
   Schedule re-baselined: pre-registration lock + E1 fetch/health
   in Sol-only time this week; Hamza's E1 audit after the thesis
   first draft (due 2026-12-20); E2 gate run late December;
   E3-E7 January per plan.
4. Panel A P9 rungs are plotted from measured control presence,
   never assumed flat at 26/26.
5. Generator arms approved (docmind-ft q8_0 + matched base q8_0;
   registry pull of the base tag approved, ~3.4 GB, at E5 prep).
   RAGAS local-judge sample approved. Groq arm: default no.

## Addenda approvals A1-A7 (appended 2026-12-24, P0 gate 7)

Recorded here so approvals live in one place; each addendum
was committed before its results existed.

- A1 QASPER replication: approved Hamza 2026-12-21, commit 3026b75.
- A2 quality ladder: approved Hamza 2026-12-21, commit c4555fc.
- A3 architecture ladder: approved Hamza 2026-12-21, commit 7c0f342.
- A4 v2 closing program: approved Hamza 2026-12-24 Class C, commit 7b231b3.
- A5 corpus-scale curve: approved Hamza 2026-12-24 Class C, commit 1afc6e3.
- A6 corrections: approved Hamza 2026-12-24 Class C, commit f368815.
- A7 measurement-bug exception: approved Hamza 2026-12-24 Class C,
  commit 16d291e; P0 execution authorized by Hamza 2026-12-24
  ("Proceed with P0 execution in Project-9 repo despite the check").
  A4.4/A4.6 remain after P0 sealed + CI green; not run in P0.
