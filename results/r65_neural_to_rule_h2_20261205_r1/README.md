# R65 neural-to-rule H2 — v1 data-feasibility failure

**Status: FAIL_DATA_AUDIT; no model fit, no H2 result.** The frozen v1 generator produced 6,000 training and 1,200 development clusters with a balanced 16-entry oracle table. Each cluster has eight queries, yielding 48,000 train queries and 9,600 development queries.

The independent structural audit found 3,638 errors, all associated with the frozen edge-count check. The configuration required `2N` unique distractor facts, with `N/2` per base relation, plus four two-edge witnesses (`2N+8` total facts). The generator sampled odd N and used `floor(N/2)`, leaving 2 missing facts on each odd-N cluster. An independent count found exactly 3,638 odd-N clusters and 3,638 clusters with a nonconforming edge count. The audit found no other error categories: labels matched the one-step oracle closure, entity/cluster IDs were split-separated, each derived relation had one TRUE and one FALSE query per cluster, and confirmation remained ungenerated.

No teacher or student model was fit, no predictions or performance metrics exist, and no R65 H2 decision was made. Preserve the generated v1 files and audit as [attempt 001](attempt_001/attempt.json). The v1 dataset is not used by v2. R65 v2 is preregistered with fresh seeds and even-only entity counts; see the [H2 plan](../../../research/R65_NEURAL_TO_RULE_KNOWLEDGE_TRANSFER_PLAN.md).

Inputs and raw outputs are preserved under `data/`; `attempt_001/SHA256SUMS.txt` hashes the failed data, audit and logs. The exact v1 config, generator, verifier, R-GCN and fixture were committed before data generation in commit `c15ecd41e85c60f2e6a9a2a07d2953f67ae62a03`. Confirmation data were not generated.
