# AGENTS.md — Project 9 operating rules

Working method: Hamza approves scope and Class C changes; Claude
plans; Sol operates, verifies, and commits; OpenCode writes
bounded code from Sol's prompts (no commit/push). Pre-register
before measuring. Frozen artifacts are append-only. Sealed runs
are one-shot; recompute-only corrections. Refuted stays refuted.
Every number traces to docs/FACTS.md and passes
scripts/check_claims.py.

Token discipline: concise output, batched work, no redundant
checks — never cut verification.

Before building anything new: check the Notion GitHub Tools
Library (including PARKED items whose revisit trigger is met).

Repo traps (from P7/P8, verified):
- CI lint = `ruff check .` AND `ruff format --check .` from repo
  root, plus the full pytest suite, before any push.
- pytest: always a FRESH `--basetemp` dir per run (reused basetemp
  dirs fail teardown with WinError 5).
- PowerShell job wrappers: plain `cd "path"` (never `cd /d`), end
  with `exit $LASTEXITCODE`; `.done` alone never proves success —
  check log tail + artifacts.
- Reranker (int8 ONNX) scores shift with batch composition (up to
  0.45 logits): fixed batching is mandatory; a batching-invariance
  test guards it.
- NVIDIA sysmem fallback stays OFF (VRAM spill caused BSODs in P8).
- Frozen inputs in evaluation/frozen/ are read-only; hash tests
  halt the run on mismatch.
- The P6/P7 vendored abstention phrase-matcher is banned; use the
  corrected primary rule (exact sentence, or short refusal first
  sentence, no citation marker, <=40 words).
- git push from SSH fails on the Windows keyring: use a Session-1
  scheduled task, or Hamza pushes from his own terminal.
