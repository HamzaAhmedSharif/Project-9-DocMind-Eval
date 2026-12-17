# E5 addendum — RAGAS capped sample (2026-12-18)

Sample: 24 answerable HOLD questions (one per paper, id-hash, seed
20261211), FT answers at R1 and R3 (48 samples), judge qwen3:8b
temperature 0 via Ollama, ragas 0.4.4, run twice.

Means (run 1 / run 2): faithfulness 0.906 / 0.898 (R1 0.869,
R3 0.943); context precision 0.786 / 0.816 (R1 0.759, R3 0.813);
context recall 0.979 / 0.958 (R1 1.000, R3 0.958). Missing values
from judge timeouts: faithfulness 4/5, precision 3/4, recall 0/0.

Binarized (score >= 0.5) Cohen's kappa between runs: faithfulness
0.282, context precision 0.695, context recall 0.657. Minimum
0.282 < 0.80, so by the pre-registered rule the RAGAS sample is
**dropped as unreliable** and its means are descriptive only, not
findings. Presence/bearing remain the primary metrics.

Raw per-sample outputs stay local (they embed retrieved context
text); summary in `reports/E5-ragas-summary.json`.
