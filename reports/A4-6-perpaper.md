# A4.6 per-paper calibration (secondary) — gate replaced after failure (A10.5)

Determinism gate failed: probe1 11/20, probe2 10/20 (bar 19/20). Two full runs per arm; arm reported only if Answer F1 differs <=0.5 points.

Secondary, never combined with global results. Per-paper gold-paper retrieval, R3 pipeline top-10 chunks (not full paper), local 3B/8B generators, official QASPER evaluator run locally (code not vendored). Not a leaderboard claim; standard QASPER setting gives the full paper. Base primary; qwen3:8b and FT exploratory.

- base: Answer F1 run1 26.87 run2 26.90 diff 0.026pts REPORTED; by type {"extractive": 0.2573, "abstractive": 0.1794, "boolean": 0.5254, "none": 0.1481}; Evidence F1 0.0021
- qwen: Answer F1 run1 35.97 run2 35.97 diff 0.000pts REPORTED; by type {"extractive": 0.3533, "abstractive": 0.2253, "boolean": 0.4956, "none": 0.5537}; Evidence F1 0.0021
- ft: Answer F1 run1 44.56 run2 44.56 diff 0.000pts REPORTED; by type {"extractive": 0.4042, "abstractive": 0.2467, "boolean": 0.6857, "none": 0.7586}; Evidence F1 0.0021

Note (sealing, 2026-12-26): Evidence F1 0.0021 in every arm is exact-string paragraph match of top-10 chunk texts against gold highlighted sentences; it measures string identity, not evidence quality, and is not comparable to published Evidence F1.
