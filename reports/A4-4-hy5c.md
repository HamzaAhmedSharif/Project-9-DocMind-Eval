# A4.4 HY5c reachable-only (2026-12-24)

Stop for Claude review; A4.6 not run. Base primary, qwen3:8b exploratory. Answered = span-token recall >=0.8 for >=1 qualifying span. Pooled R1+R3 pairs, paper-cluster bootstrap 10,000 seed 20261211.

Preflight: {"reachable_questions": 885, "contexts": 1770, "group_counts": {"neither": 1228, "bearing": 416, "fragment": 45, "spurious": 81}, "pnb_pairs_pooled": 126, "context_rebuild_hash_identical": true, "max_prompt_words": 1929, "prompt_token_guard": "words*1.4 < 8192-250 for all", "estimate_gens": 3540, "estimate_hours_base2s_qwen4.6s": 3.25}
Determinism base 14/20. Context rebuild hashes identical twice.

| arm | bearing | fragment | spurious | neither | bearing-PNB [CI] | bearing-fragment [CI] |
|---|---|---|---|---|---|---|
| base (primary) | 265/416=0.637 | 24/45=0.5333 | 46/81=0.5679 | 40/1228=0.0326 | 0.0815 [-0.0206, 0.1842] | 0.1037 [-0.0477, 0.2546] |
| qwen (exploratory) | 261/416=0.6274 | 22/45=0.4889 | 41/81=0.5062 | 32/1228=0.0261 | 0.1274 [0.0137, 0.2411] | 0.1385 [-0.0451, 0.3136] |

**HY5c: INCONCLUSIVE** (floor 0.15, PNB pairs 126).
Title by A8.3: **Where RAG Loses the Answer**.

Deviations disclosed: determinism base 14/20 on repeated checks (greedy seed 20261211; Ollama nondeterminism on some long prompts). Qwen exploratory first pass returned empty responses (think mode consumed budget); discarded and rerun think-off as in A2/A3/A4.5, base cache unchanged. Generation process died once at 2720/3540 with no error in log; resumed from cache detached and completed 3540/3540.
