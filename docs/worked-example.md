# Worked example — one evidence sentence, cut then whole

Selection rule (documented before picking): shuffle the CC BY
HOLD facts with seed 20261211; take the first whose evidence
sentence (80–600 normalized characters) is **not** whole inside
any R0 chunk of its paper but **is** whole inside an R3
sentence-aligned chunk, verified against the chunk tables. That
fact is h76#0. Only CC BY text is shown; no non-CC-BY chunk text
appears anywhere in this repo.

**Paper:** "Online Finetuning Decision Transformers with Pure RL
Gradients" (arXiv:2601.00167), CC BY 4.0. Attribution: the
paper's authors, via arXiv; text below is quoted under CC BY 4.0.

**Question (h76):** Which sampling strategy prioritizes uncertain
states to improve exploration?

**Evidence sentence (p. 2):**

> Specifically, we adapt GRPO to Decision Transformers (GRPO-DT)
> and introduce three key modifications: (i) a sub-trajectory-based
> optimization objective that enables fine-grained credit
> assignment, supported by either environment resetting (Mhammedi
> et al., 2024; Kazemnejad et al., 2025) or an auxiliary
> Q-function; (ii) a sequence-level importance ratio that improves
> training stability and efficiency; and (iii) an active sampling
> strategy that prioritizes uncertain states to enhance
> exploration.

**Under R0/R1/R2 chunking (150-word windows, 25-word overlap)**
the sentence is cut: chunk `2601.00167#4` ends mid-sentence at
"…and (iii) an", and chunk `2601.00167#5` resumes at "active
sampling strategy that prioritizes uncertain…". The answer-bearing
clause (iii) is split across the boundary, so no single retrieved
chunk bears the whole sentence — presence without bearing.

**Under R3 sentence-aligned chunking** the same sentence sits
whole inside chunk `2601.00167#r3-4` (and its overlap twin
`#r3-5`), ending "…prioritizes uncertain states to enhance
exploration." One retrieved chunk now bears the evidence.

This is the mechanism behind the ladder: 150-word windows cut
8.2% of HOLD evidence sentences (16.3% on QASPER); aligned
chunking cuts 0% on HOLD (7.2% on QASPER, where some evidence
spans exceed the chunk cap). See `reports/S1-qasper-replication.md`.
