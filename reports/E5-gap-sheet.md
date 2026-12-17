# E5 gap classification — label each case (blind)

Categories: absent / present-not-bearing / bearing-not-answered / bearing-answered-but-scorer-miss / bearing-refused / other.
For each case write your label. Evidence sentence and gold fact are shown; whether they were in the retrieved context is NOT shown — judge from the answer and evidence.

## Case 1 (R3 h35 fact 0)
- Question: Why did the study advise founders to build search foundations rather than optimize directly for AI discovery?
- Gold fact: traditional SEO signals
- Evidence sentence: for perplexity, traditional seo signals like referring domains (r = +0.319, p < 0.001) and product hunt ranking (r = -0.286, p = 0.002) predicted visibility.
- Model answer: The study advised founders to build search foundations rather than optimize directly for AI discovery because the fundamental discoverability barrier remains, and GEO optimization doesn't help new products break into AI visibility [c3]. This approach is supported by the finding that GEO scoring showed no correlation with actual discovery rates [c10].
- Your label: 

## Case 2 (R1 h11 fact 0)
- Question: Why do distillation methods designed for static knowledge graphs struggle when applied to temporal knowledge graphs?
- Gold fact: do not explicitly incorporate temporal information
- Evidence sentence: however, most existing distillation methods focus on static knowledge graphs and do not explicitly incorporate temporal information (park et al., 2019).
- Model answer: Distillation methods designed for static knowledge graphs struggle when applied to temporal knowledge graphs because they fail to adequately capture the temporal dependencies inherent in TKGs, often resulting in degraded reasoning performance [c1].
- Your label: 

## Case 3 (R3 h21 fact 0)
- Question: What does the Q* verification mechanism do to check whether generated code matches the user query?
- Gold fact: reverse translating generated code
- Evidence sentence: q* performs semantic verification by reverse translating generated code back into natural language to assess alignment with the original query.
- Model answer: The Q* verification mechanism checks whether generated code matches the user query by translating the generated code back into a natural language query and comparing it with the original query to assess their semantic alignment [c1]. This process involves two stages: reverse translation and semantic matching [c2].
- Your label: 

## Case 4 (R3 h59 fact 0)
- Question: Why does ADAR generate negative samples instead of drawing them from the item pool?
- Gold fact: lack fine-grained control
- Evidence sentence: second, existing methods lack fine-grained control in the negative sampling process.
- Model answer: ADAR generates negative samples instead of drawing them from the item pool because it aims to model the degradation of positive samples through a diffusion process, allowing for fine-grained control over sample hardness [c10]. This approach enables the generation of informative and challenging negative samples that can enhance the performance of recommendation models [c9].
- Your label: 

## Case 5 (R1 h78 fact 0)
- Question: How much longer are valid forecast horizons with Sequential RC than with LSTM and RNN baselines?
- Gold fact: 15–25% longer valid forecast horizons
- Evidence sentence: using both low-dimensional chaotic systems (lorenz63) and high-dimensional physical simulations (2d vorticity and shallow-water equations), sequential rc achieves 15–25% longer valid forecast horizons, 20–30% lower error metrics (ssim, rmse), and up to three orders of magnitude lower training cost compared to lstm and standard rnn baselines.
- Model answer: I could not find relevant information in the indexed documents.
- Your label: 

## Case 6 (R1 h43 fact 0)
- Question: Why does the CoT method outperform the embedding benchmark for e-commerce query categorization?
- Gold fact: ranked categories at each taxonomy level
- Evidence sentence: it iteratively predicts ranked categories at each taxonomy level, moving from root to leaf categories.
- Model answer: The CoT method outperforms the embedding benchmark for e-commerce query categorization because it combines simple tree-search with LLM semantic scoring, which enhances the accuracy of the classification results [c1]. This approach is supported by the findings that CoT BFS outperforms the baseline model, especially in terms of F1 and precision [c2].
- Your label: 

## Case 7 (R1 h01 fact 0)
- Question: In the patent-description evaluation framework, what kind of constraints does the legally constrained reasoning stage add?
- Gold fact: injecting statutory constraints
- Evidence sentence: the contributions of this work are as follows: • first structure-aware framework for patent descriptions: we introduce pat- deval, the first multi-dimensional frame- work dedicated to patent description, bridg- ing the critical gap in evaluating long-form structural coherence and statutory enablement absent in prior claim-focused metrics. • chain-of-legal-thought (colt): we pro- pose a legally-constrained reasoning strat- egy that extends standard cot by injecting statutory constraints and enforcing sequential patent-law analysis, reliably simulating the rigorous examination process of a phosita. • reference-free evaluation paradigm: we establish a source-anchored framework that evaluates descriptions directly against the source technology, accommodating the “one- to-many” nature of valid patent drafting where conventional reference-based metrics fail.
- Model answer: The legally constrained reasoning stage adds constraints such as enablement and written description requirements under 35 U.S.C. 112(a) [c4].
- Your label: 

## Case 8 (R1 h75 fact 0)
- Question: Why does hindsight return relabeling destabilize importance-sampling reinforcement learning for Decision Transformers?
- Gold fact: mismatch in importance ratios
- Evidence sentence: relabeling rtgs used during rollout with returns observed afterward introduces a mismatch in importance ratios, leading to unstable optimization and degraded performance (fig. 1).
- Model answer: Hindsight return relabeling destabilizes importance-sampling reinforcement learning for Decision Transformers because it causes the importance-sampling ratio πθ (a|s,g) πθold (a|s,g) to become highly unstable, leading to unreliable importance weights and unstable updates [c4]. This inconsistency arises from the mismatch in the conditioning variable g, where the learner conditions rollouts on a high RTG gonline for optimistic exploration, but the achieved RTG gactual is often much lower [c9].
- Your label: 

## Case 9 (R1 h73 fact 0)
- Question: What does GRPO stand for in the online Decision Transformer method?
- Gold fact: Group Relative Policy Optimization
- Evidence sentence: in contrast, recent progress in llm finetuning shows that pure rl methods—such as group relative policy optimization (grpo, shao et al., 2024)—can substantially improve reasoning and alignment (guo et al., 2025; team, 2025).
- Model answer: GRPO stands for Group Relative Policy Optimization. This is supported by the context in [c6].
- Your label: 

## Case 10 (R1 h51 fact 0)
- Question: Why does a recommender that maximizes satisfaction increase creator clustering?
- Gold fact: greedily optimizes for user satisfaction
- Evidence sentence: our main contributions are as follows: • we propose a framework that captures the dynamic interplay between socially-connected users, strategic content creators, and the rs, and characterize the relationship between content person- alization and opinion polarization. • we show that a rs that greedily optimizes for user satisfaction leads to opinion cluster formation among creators. • we propose a social-network–aware recommender, rs(d), where the parameter d (number of user hops) controls the trade-off between user satisfaction and the extent of creator clustering, with low d leading to higher satisfaction but more clusters, and high d reducing clusters at the cost of satisfaction. • we test our algorithm experimentally and showcase that when only accounting for engagement maximization, rs increase opinion clusterization effects over the users population.
- Model answer: A recommender that maximizes satisfaction increases creator clustering because it leads to a greedy approach that focuses on matching users with content that perfectly matches their existing opinion, resulting in polarized opinions and clusterization behavior [c8]. This approach is criticized as it neglects the diversity of opinions, leading to the formation of clusters around creators [c10].
- Your label: 

## Case 11 (R1 h86 fact 0)
- Question: What improvement in chrF score does the framework achieve over uniform protection at 1 dB SNR?
- Gold fact: 6.8% higher chrF scores
- Evidence sentence: experiments show statistically significant gains over uniform protec- tion, achieving 6.8% higher chrf scores and 9.3% better entity preservation at 1 db snr.
- Model answer: The framework achieves a chrF score of 0.3123 at 1 dB SNR, which is an improvement over uniform protection [c7].
- Your label: 

## Case 12 (R1 h62 fact 0)
- Question: How many specific service issues does the pipeline categorize?
- Gold fact: 36 specific service issues
- Evidence sentence: analyzing over 16,000 tripadvisor reviews for egyptair and emirates (2016–2025), the study utilizes a multi-stage pipeline to categorize 36 specific service issues.
- Model answer: The pipeline categorizes 36 specific service issues [c1].
- Your label: 

## Case 13 (R1 h17 fact 0)
- Question: What aggregation model does the Japanese-English translation benchmark use to convert pairwise comparisons into win rates?
- Gold fact: Bradley–Terry model
- Evidence sentence: pairwise results are aggregated with a bradley–terry model [1] and reported as win rates plus a normalized 0–10 “lt” score derived from a logistic transform of fitted log-strengths.
- Model answer: The Japanese-English translation benchmark uses a Bradley–Terry model to convert pairwise comparisons into win rates [c2]. This model accounts for opponent strength, making a win against a strong anchor contribute more to the fitted score than a win against a weak anchor [c5].
- Your label: 

## Case 14 (R3 h88 fact 0)
- Question: Which dataset is used for the comprehensive evaluation of the proposed framework?
- Gold fact: AG News dataset
- Evidence sentence: the principal contributions of this work are: • a reinforcement learning framework for adaptive, per-dimension unequal error protection via dis- crete repetition count allocation. • a composite semantic distortion metric balancing global embedding similarity and entity-level cor- rectness. • empirical demonstration that policies trained at moderate (8-bit) quantization generalize effec- tively to aggressive (4-bit) quantization, maintain- ing high fidelity while halving bandwidth. • the insight that code structure must match se- mantic granularity: repetition coding enables per- dimension adaptation where conventional block codes fail or prevent it. • a robust actor-critic algorithm with entropy regu- larization and formal convergence guarantees. • comprehensive evaluation on the ag news dataset across snr regimes, quantization levels, and chan- nel models.
- Model answer: The dataset used for the comprehensive evaluation of the proposed framework is the AG News subset [c1].
- Your label: 

## Case 15 (R3 h25 fact 0)
- Question: Which four recurring error types appear in the generated multilingual counterfactuals?
- Gold fact: four common error patterns
- Evidence sentence: third, we report four common error patterns observed in the gener- ated counterfactuals: copy-paste, negation, incon- sistency and language confusion.
- Model answer: The four recurring error types in the generated multilingual counterfactuals are copy-paste, negation, inconsistency, and language confusion [c3].
- Your label: 

## Case 16 (R3 h69 fact 0)
- Question: What quantity does SHAP concentration measure?
- Gold fact: fraction of total feature importance concentrated
- Evidence sentence: we propose shap concentration—the fraction of total feature importance concentrated in the top feature—as a pre-deployment diagnostic for conformal prediction vulner- ability.
- Model answer: SHAP concentration measures the fraction of importance in the top feature [c2].
- Your label: 

## Case 17 (R1 h59 fact 0)
- Question: Why does ADAR generate negative samples instead of drawing them from the item pool?
- Gold fact: lack fine-grained control
- Evidence sentence: second, existing methods lack fine-grained control in the negative sampling process.
- Model answer: ADAR generates negative samples instead of drawing them from the item pool because existing methods tend to mis-label potentially positive but unobserved items as negatives and lack precise control over negative sample selection [c10].
- Your label: 

## Case 18 (R3 h91 fact 0)
- Question: Why does SSI-GAN use semi-supervised adversarial learning for neuronal spike classification?
- Gold fact: scarcity of labeled data
- Evidence sentence: to address the scarcity of labeled data problems, we propose a new generative adversarial network (gan) architecture that we call the semi-supervised swin-inspired gan (ssi-gan).
- Model answer: SSI-GAN uses semi-supervised adversarial learning for neuronal spike classification to address the scarcity of labeled data problems, reducing manual labeling efforts by 97-99% compared to fully supervised methods [c1]. This approach allows the model to achieve high accuracy with minimal labeled data, making it practical for high-throughput electrophysiological screening applications [c2].
- Your label: 

## Case 19 (R1 h55 fact 0)
- Question: Why does the scientific dataset recommender use a two-stage retrieval mechanism?
- Gold fact: balance retrieval effectiveness and efficiency
- Evidence sentence: it incorporates a two- stage retriever to balance retrieval effectiveness and efficiency in our large-scale setting.
- Model answer: The scientific dataset recommender uses a two-stage retrieval mechanism to balance effectiveness and efficiency in large-scale dataset sharing services [c4]. The first stage retrieves top-𝑁 candidate datasets based on query embedding and pre-filtering, and the second stage uses a reranker to fine-grained late interaction between the token-level embeddings of the query and candidates [c9].
- Your label: 

## Case 20 (R3 h57 fact 0)
- Question: What continuous process does ADAR simulate with diffusion?
- Gold fact: continuous transition from positive to negative
- Evidence sentence: instead of relying on negative samples drawn from the existing item pool, we aim to model a continuous transition from positive to negative samples to address these limita- tions.
- Model answer: ADAR simulates a continuous transition from positive to negative by progressively corrupting positive samples through a diffusion process [c2]. This process allows for fine-grained control over sample hardness [c4].
- Your label: 

## Case 21 (R1 h50 fact 0)
- Question: How many users does the Facebook-ego dataset contain?
- Gold fact: 4039 users
- Evidence sentence: we then demonstrate our findings on the facebook-ego dataset mcauley & leskovec (2012), which comprises the social network of 4039 users.
- Model answer: The Facebook-ego dataset contains 4039 users [c3].
- Your label: 

## Case 22 (R1 h37 fact 0)
- Question: What does the MACA framework stand for?
- Gold fact: Metadata-Aware Cross-Model Alignment
- Evidence sentence: we present metadata-aware cross-model alignment (maca), which distills a calibrated metadata aware llm re-ranker into a compact student retriever, avoiding online llm calls.
- Model answer: The MACA framework stands for Metadata-Aware Cross-Model Alignment [c1].
- Your label: 

## Case 23 (R1 h60 fact 0)
- Question: What embedding dimension do the recommendation experiments use?
- Gold fact: embedding dimension is fixed to 64
- Evidence sentence: the embedding dimension is fixed to 64, and the embedding parameters are initialized with the xavier initialization (glorot and bengio 2010).
- Model answer: I could not find relevant information in the indexed documents.
- Your label: 

## Case 24 (R1 h69 fact 0)
- Question: What quantity does SHAP concentration measure?
- Gold fact: fraction of total feature importance concentrated
- Evidence sentence: we propose shap concentration—the fraction of total feature importance concentrated in the top feature—as a pre-deployment diagnostic for conformal prediction vulner- ability.
- Model answer: SHAP concentration measures the mean absolute SHAP value of the top-ranked feature computed on validation data using TreeExplainer [c5].
- Your label: 

## Case 25 (R1 h10 fact 0)
- Question: What average improvement over FitNet did the proposed distillation method achieve on the YAGO dataset for the TADistMult model?
- Gold fact: average improvements reach 2.77 percent
- Evidence sentence: the average improvements reach 2.77 percent on the yago dataset and 3.28 percent on the wiki dataset, which further validates the effectiveness of the proposed approach.
- Model answer: The proposed distillation method achieved an average improvement of 2.77 percent on the YAGO dataset for the TADistMult model [c1].
- Your label: 
