# Experimental protocol

## Controls

| Group | Representation | Execution |
|---|---|---|
| A | Classical features or rules | Fixed classical mechanism |
| B | Modern teacher representation | Same classical mechanism |
| C | Distilled or compiled lightweight representation | Same classical mechanism, no teacher at deployment |
| D | Learned representation | Strong attention teacher |
| E | Directly learned lightweight features | Same classical mechanism |
| F | Direct training | General lightweight non-attention baseline |
| G | Distillation | General lightweight non-attention baseline |
| O (optional) | Oracle representation | Classical mechanism; diagnostic, not deployable |

Control data, splits, tuning and training budgets, and record residual differences. A/B/C fix the algorithm, not necessarily its learned parameters or input dimension. Compare against optimized conventional methods, not just weak historical implementations.

## Pre-register each study

H: task, metric, threshold, environment and falsifiable hypothesis.
T: data and split identifiers, comparison groups, sample size and seeds, tuning budget, commands and stopping rule.
D: PASS/FAIL/UNCERTAIN/NOT_RUN criteria.
C: alternative explanations and failure modes (e.g. encoder cost, loss of information, state/graph growth, weak baseline).
U: test-example and training-seed uncertainty, measurement noise and assumptions.

A provisional H2 target for classification or QA is accuracy within 1 percentage point of a strong teacher, at least 2× lower batch-1 end-to-end latency, and no increase in persistent bytes or peak RSS. Change targets only before evaluation and justify task-specific measures. Require confidence bounds to meet pre-specified noninferiority and efficiency margins before claiming PASS; overlapping boundaries or uncontrolled confounds are UNCERTAIN. H1 requires evidence of improvement over A. H3 requires a specific pre-registered benefit over F/G. Report individual metrics even when the combined hypothesis fails.

## Evaluation and uncertainty

Fix train/validation/test before training. Use validation for model selection and an independent holdout for confirmatory tests. The historical digits split is already inspected and is exploratory only. Record hashes and data provenance. Screen with at least three seeds; justify confirmatory sample size and seed count by pilot variability. Use paired confidence intervals for shared evaluation examples and distinguish example variation from training-seed variation. Address repeated testing and multiple comparisons. Define out-of-distribution tests before evaluation. Do not generalize synthetic or classification results to open-ended language capability.

## Resource measurements

Report CPU/GPU model, OS, runtime/backend, versions, ABI where relevant, dtype, thread count, actual/nominal clock and pinning policy, batch and input/output length. Use matched hardware and backend where practical, warmups and repeated timing blocks; report median, range and uncertainty. Synchronize accelerators as needed. Measure encoding, retrieval, reasoning and decoding in the end-to-end path. Include all weights, tables, graphs, indices and persistent state. Measure peak RSS in isolated processes; report energy only when measured. Record offline teacher and compilation cost separately. Report throughput and online update costs when relevant. Never count hidden teacher/API calls as attention-free deployment.

## Publication and audit

For each run keep a plan, manifest (commit, commands, versions, hardware, seeds, split hashes), raw metrics and predictions where legally shareable, logs and a reproducible report. Do not overwrite historical artifacts. Include failed runs and negative comparisons. Verify published numbers against raw data and document missing measurements and confounds. Do not commit credentials, private data, or third-party material without redistribution rights. Public visibility is not a substitute for a license. A historical experiment and an independent reproduction are distinct evidence.
