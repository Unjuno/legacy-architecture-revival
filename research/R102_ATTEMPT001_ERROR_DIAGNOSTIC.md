# R102 attempt 001: development error diagnostic

Date: 2026-12-07. Scope: descriptive analysis of the already archived development metrics for [attempt 001](../results/faustus_r102_h3_20261207_r1/README.md). This note does not change the preregistration, select a new model, or authorize confirmation scoring.

## Status and inference boundary

Attempt 001 is `NOT_RUN_CONFIRMATION / DEV_SCREEN_FAIL`. The independently audited synthetic input and M0 labels are intact, and the frozen 5-seed GNN misses the predeclared quality gate by a wide margin. These development observations may guide a new preregistration, but cannot be reused as fresh evidence or tuned against repeatedly. No claim about the limit of all learned executors, H1/H2, FAUSTUS natural-language acquisition, or historical failure cause follows.

## Descriptive observations

From `models/development_screen.json`, thresholds were calibrated per property on development and the same thresholds were used across the four dev cells. Averaged over five model seeds and four cells, K=8 property F1 was Elaboration 0.4339, Ref 0.7202, Filler 0.2394, View 0.4179, Constraint 0.6925. For K=16 the respective values were 0.4411, 0.7103, 0.2353, 0.4046, and 0.6840. Thus Ref and Constraint are relatively easier; Filler is weakest. This is an aggregate description, not a statistically independent property comparison.

The degree-2 cells are much harder than degree-8 cells in the first saved model. At K=8, 256/2 per-property F1 ranges from 0.144 (Elaboration) to 0.821 (Constraint), while 256/8 ranges from 0.343 (Filler) to 0.776 (View); 800/2 similarly has low Elaboration/Filler/View F1. Exact full accepted-set accuracy is zero in nearly all cells, with occasional 0.25–0.5% cases. K=16 has slightly higher overall macro-cell micro-F1 but lower median per-marker exact-set accuracy than K=8 across seeds, and roughly 1.91× K=8's median dev route latency. These numbers are development-only.

## Interpretation and competing explanations

The main observed gap is not merely a small threshold/calibration miss: property F1 itself remains moderate or poor, and an exact set requires every marker-node-property decision to match. The low-degree vs high-degree difference is consistent with a sensitivity to graph connectivity/distribution, but it does not identify the cause. Plausible alternatives include limited fit graph/seed coverage, severe positive/negative imbalance, recurrent update/aggregation capacity, path-length and closure complexity, threshold calibration, or an interaction among them. The current summary does not include a frozen per-path-distance/error decomposition, and should not be retroactively presented as such.

There is no evidence that increasing recurrent depth alone fixes the task: K=16 modestly raises micro-F1 but leaves exact-set quality near zero and raises latency. This is not a controlled depth-only causal claim, since checkpoints are optimized jointly across the registered objective and outputs depend on thresholding.

## Next registered-cycle design

Before any new run, prepare R102 attempt 002 with a new preregistration and fresh fit, development, and confirmation graph-seed clusters. The next falsifiable mechanism hypothesis should isolate whether path-propagation supervision and coverage, rather than depth alone, explain the poor exact sets. Compare a fixed recurrent executor trained with the frozen endpoint loss against one trained with an additional per-step/path-prefix supervision signal, holding graph generator, parameter count, optimizer budget, seed count, and inference executor constant; any auxiliary signal must be computed only on fit targets and be explicitly charged as offline cost. Keep M0 and an adequately screened small MLP as comparators. Define the development gate and per-property/path-length diagnostics before generating data; confirmation stays unopened unless all quality gates pass. Measure complete inference route and isolated-process peak memory with the same CPU/backend/thread profile. If the additional supervision cannot be justified from the registered path language without changing the target, do not run this comparison; instead test a distinct architecture-capacity hypothesis in a separate preregistration.

This proposal is not yet preregistered or authorized for execution. It is a candidate next question, not an R102 result. R75's pending independent semantic review and a rights-cleared natural-language-to-structure route remain separate H1 prerequisites; this synthetic diagnostic cannot substitute for them.
