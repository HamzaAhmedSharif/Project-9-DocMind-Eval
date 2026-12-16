PROJECT 9 PRE-REGISTRATION (locked before any HOLD result exists)
Repository: HamzaAhmedSharif/Project-9-DocMind-Eval. Date: 2026-12-16. Seed: 20261211.

1. LOCKED INPUTS
 HOLD file (P8 head 00a27a5) sha256 43B7637E2841B81EEF50E8745B7275F2ABEADAEC5AF975C3423E631A5BE6A8B3.
 Manifest (P7 v1.0.0 head 1ed8f06) sha256 909253FE35904AA6AAEF2057F08D3B4B045C6FE1C7A9D4B19D0492D230E0B9B0.
 Control: the 12 Transformer-paper questions (26 key facts) and the 4 absent questions, frozen scorer copy (hash in PROVENANCE.json).
 Extraction: pypdf at the version pinned in the P8 lock; per-paper text hashes equal P8's extract_hashes.json.
 Dense model: all-MiniLM-L6-v2 (fastembed ONNX), unchanged. Reranker: Xenova/ms-marco-MiniLM-L-6-v2 int8, scored at batch size 1.
 Prompt: P7 p7-v3 builder (vendored); closed-book prompt (section 6 below) hashed here.
 Abstention rule: the corrected primary rule vendored from Project 8 with its tests; the old negation-phrase matcher is banned.

2. SYSTEMS (one variable per rung; final top_k = 10 everywhere; no parameter is tuned on HOLD)
 R0  dense top-10 (150/25 word chunks, first-word page). This reproduces the P6/P7 dense stack.
 R1  dense top-25 -> rerank (batch 1) -> top-10. This is the Project 7.3 system and the P9 baseline. The gain R0->R1 is credited to Project 7.3.
 R2  dense top-25 + BM25 top-25 -> RRF (k=60, equal weights, ties by dense rank) -> top-25 pool -> rerank (batch 1) -> top-10.
     BM25: Okapi, k1=1.5, b=0.75, lowercase [a-z0-9]+, fixed English stopword list, no stemming.
 R3  as R2 with sentence-aligned chunks: target 150 words, never cutting a sentence, overlap by whole sentences covering >= 25 words, hard maximum 250 words (longer sentences logged).
 R4  (conditional on the E6 trigger) as R3 with a rewritten first-stage query; the reranker scores the original question.
 Sensitivity runs (RRF k in {20,100}, BM25 with stemming, sentence-aligned at 100 and 200 words, Postgres ts_rank_cd) are exploratory, labelled so, and never select anything.

3. DEFINITIONS
 Fact: a key-fact item of an answerable HOLD question (or one of the 26 control facts).
 Presence: any accept pattern matches the normalized concatenated retrieved context.
 Bearing: the fact's evidence sentence (annotated from the paper text and the verbatim span only) appears, after normalization, whole inside one retrieved chunk.
 Answered: any accept pattern matches the generator output. Bleed: answered and not present.
 Presence recall@10, bearing recall@10, answered recall: shares of facts. Gap_ret = presence - bearing. Gap_gen = bearing - answered.
 Evidence-sentence annotation: one deterministic splitter (spec committed with this file, 30 hard cases tested); at least 95% automatic; manual cases flagged; 20-item human audit.

4. HYPOTHESES (units: facts, clustered by paper on HOLD and by question on the control; all paired unless stated)
 Outcome rule for every hypothesis of the form "improves by at least delta": CONFIRMED if the 95% CI lower bound is above 0 and the point estimate is at least delta; REFUTED if the CI upper bound is below delta; otherwise INCONCLUSIVE. "Refuted" includes a real gain smaller than delta, and is worded "refuted at the pre-registered floor".
 HY1 (hybrid first stage). On HOLD, R2 improves bearing recall@10 over R1 by at least 0.03 (absolute).
 HY2 (contamination, closed book). The base q8_0 model with no context has higher key-fact coverage on the 12 Transformer questions than on HOLD answerable questions by at least 0.10 (absolute). Two-sample contrast; the control is resampled by question, HOLD by paper.
 HY3 (sentence-aligned chunking). On HOLD, R3 improves bearing recall@10 over R2 by at least 0.03, and R3's presence recall@10 is not lower than R2's by more than 0.03 (CI lower bound above -0.03). If the bearing part is confirmed and the presence constraint fails, the report says "confirmed with presence cost".
 HY4 (the gap exists). On HOLD at R1, Gap_ret is at least 0.05 (CI lower bound above 0).
 HY5 (bearing predicts answerability). FT arm, HOLD, R1: the answered rate among bearing facts exceeds the answered rate among present-but-not-bearing facts by at least 0.15. NOT ASSESSABLE if the number of present-but-not-bearing facts is below 15 at R1; then pool R0 to R3 (fact-rung pairs clustered by paper); if still below 15, report "not assessable".
 HY6 (conditional on the E6 trigger). On HOLD, R4 improves bearing recall@10 over R3 by at least 0.03.
 No other comparison is presented as a finding without the label "exploratory".

5. STATISTICS
 Cluster bootstrap, unit = paper (HOLD) or question (control), 10,000 resamples, numpy default_rng seeded 20261211, percentile 95% intervals, no bias correction, the same resampled clusters for both systems in paired comparisons. Report n facts, n questions, n papers. No multiplicity correction; all hypotheses are reported whatever the outcome. E0 commits scripts/power_sim.py and its output (minimum detectable effect at assumed discordance of 5%, 10% and 15%); E2 appends the observed discordance without changing this file.

6. GENERATORS AND PROBES (E5)
 Primary arm: docmind-ft q8_0 in Ollama (digest recorded at E0). Control arm: Llama 3.2 3B Instruct q8_0 (matched quantization; digest recorded).
 Rungs: FT at R0-R3 on HOLD (96) and the control set (16); base at R1 and the best-bearing rung (highest HOLD bearing recall in the sealed results, ties to the earlier rung).
 Decoding: greedy (temperature 0), fixed seed, num_predict 200, raw configuration (no evidence gate, no validators), prompt p7-v3, chunks ordered by final rank, top_k 10; prompt_eval_count must stay below num_ctx minus 250 for every prompt.
 Closed-book prompt (base arm, no context, num_predict 120): "You are answering from your own knowledge only; no documents are provided. Answer the question in one to three sentences. If you do not know, say that you do not know.\n\nQuestion: {question}\n\nAnswer:"
 RAGAS (secondary, descriptive): 24 answerable HOLD questions, one per paper chosen by id hash with the seed above, at R1 and the best-bearing rung, FT arm only; judge = local qwen3:8b (Ollama, temperature 0); metrics = faithfulness, context precision, context recall; judge run twice; if binarized agreement (kappa at score >= 0.5) is below 0.80, RAGAS is reported as unreliable and not used. Library version pinned after checking the live documentation.
 Groq 120B (optional, exploratory): R1 on HOLD only, ledger permitting, separate days, failures recorded "not measured".

7. VERSIONING AND LEDGER
 Every retrieval and generation run appends to reports/ledger.jsonl (run id, rung, arm, set, code hash, config hash, output hash, UTC time). A run may be repeated only to verify an identical output hash. A code or config change creates a new labelled version; all versions appear in every table. After this commit, changes to this file are dated addenda only. Changing a frozen input, a hypothesis, a floor or a seed is a Class C decision (Hamza).

8. WHAT P9 DOES NOT CLAIM
 No generator claim (P8's refuted hypotheses stay refuted); no claim that hybrid or sentence-aligned chunking improves generation unless E5 shows it; no generalization beyond 24 computer-science papers; the rerank gain is Project 7.3's.
