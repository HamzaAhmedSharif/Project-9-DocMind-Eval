# A9 noise audit + A4.6 gate stop (2026-12-25)

Diagnosis: OLLAMA_NUM_PARALLEL unset on server (bat env does
not reach server process); server env OLLAMA_FLASH_ATTENTION=1,
OLLAMA_KV_CACHE_TYPE=q8_0. Serial client, seed fixed, temp 0.
Gate prompts are long (prompt_eval ~2100-2500, many 200-token
outputs); divergence concentrated in long generations.
Probes: failing prompts later identical 6/6 in isolation;
keep_alive=0 5/6, keep_alive=-1 0/6 on failing subset.
Cache key A4.4: arm/rung/qid only. A9 key sha256(model|prompt|options).

A9.1: n=200, groups {'neither': 139, 'bearing': 45, 'fragment': 6, 'spurious': 10}, 60 late-cache rows
(true resumed rows were qwen; base rows all pre-stall, so
late-cache stratum disclosed as proxy). Rerun1 vs rerun2
text-identical 0.995,
answered flips 0.0.
Vs sealed: identical 0.955/
0.95, flips 0.0 both.
Sample bearing-PNB sealed/reruns all
0.0333. Noise caveat not
required (flips <=5%). Verdict rows unchanged.

A9.2 span rarity exploratory: reports/A9-2-span-rarity-summary.json.

A9.3 gate: 14/20 identical, twice. STOP. A4.6 not generated.
Pytest: 11 collected (abstention 2 incl a4_4 scoring, claims 1,
frozen 3, ledger 3, prereg 1, +1); verdict-bearing modules
without direct tests: most runners (retrieval, chunking,
fusion, bootstrap in run_* scripts).
