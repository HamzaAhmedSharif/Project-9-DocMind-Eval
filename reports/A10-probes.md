# A10 determinism probes — both failed, fallback sealed 2026-12-26 (2026-12-25)

E5 server settings unrecorded (git grep: no OLLAMA_ settings
before A9 report). A4.4 server: NUM_PARALLEL unset,
FLASH_ATTENTION=1, KV_CACHE_TYPE=q8_0.
Probe1 (NUM_PARALLEL=1 explicit, identical dummy before every
generation, same 20 prompts): 11/20 identical, FAIL (<19).
Probe2 (flash off, KV f16, weights q8_0): 10/20, FAIL.
Gate unchanged, prompts unchanged. A10.5 fallback triggered:
two full A4.6 runs per reported arm, separate run caches,
arm reported only if Answer F1 diff <=0.5 points, labelled
gate replaced after failure.
Incident: leftover llama-server runners from killed servers
held VRAM, partial CPU offload (~10s/gen); killed all,
clean restart, resumed from cache. Base pace then 3.0s/gen
(100 gens/299s). All-arms double-run estimate ~9.6h;
base-only ~2.4h. Decision needed: reported arms scope.
Parallel deliverables prepared: figures, trail, cards,
technical note skeleton, S6 chunking CLI + tests.
