# R25 FewRel sparse distillation screen

Status: **H2 FAIL for this student/task screen; independent deployment-path replay passes with a recorded batch-context discrepancy.** Train-only source holdout; public validation and hidden test remain unopened. This result does not reject sparse models or distillation generally.

## Registered question and data

R25 asks whether an attention-free sparse linear student distilled from a pinned MiniLM relation classifier preserves accuracy within 1 percentage point while reducing complete-path latency at least 2× and keeping model size/RSS no larger than the teacher. The registered protocol is [R25](../../research/R25_FEWREL_SPARSE_DISTILLATION_PLAN.md). The data are from the author-pinned FewRel 1.0 `train_wiki.json` payload (CC BY-SA 4.0; SHA-256 `8e9e58a05d559be773cbe18a8d4a16ba17e6d397663f9f05a056f894a94b92c1`; Git blob `4fee283724b455bab1fcbf76bfdef02283bb44f5`). All source IDs from R22/R23/R24 were excluded before the frozen split. This produced 22,245 training and 5,590 held-out examples across the same 64 relation labels. It tests held-out instances, not unseen relations.

The teacher is the pinned quantized MiniLM ONNX encoder plus logistic regression fit on the train partition. The sparse student uses 32,768 signed hashed word/character n-gram dimensions and minimizes teacher cross-entropy on five-fold out-of-fold teacher probabilities. The direct gold-label sparse classifier is a diagnostic. The soft-target optimizer converged in 46 iterations; teacher folds, final teacher, and hard diagnostic had no convergence warnings.

## Results

| System | Held-out accuracy | Cold complete path, mean of 5 runs | Mean throughput | Serialized model + metadata |
|---|---:|---:|---:|---:|
| MiniLM teacher, evaluation-only batches | 49.91% | 140.29 s / 5,590 examples | 39.85 examples/s | 23,617,532 bytes |
| Distilled sparse student | 36.71% | 5.35 s / 5,590 examples | 1,045.49 examples/s | 7,855,322 bytes |
| Directly supervised sparse diagnostic | 45.10% | Not timed | Not measured | 7,855,322 bytes |

Student minus teacher accuracy is **−13.20 percentage points**, stratified source-instance bootstrap 95% CI **[−14.28, −12.13]** (10,000 draws, seed 25012026). This is wholly below the frozen −1 pp noninferiority margin. H2 **FAILS** for this registered student. The teacher/student complete-path latency ratio is **26.26×** (paired five-run bootstrap 95% CI **[25.57, 26.99]**, seed 25012027); student is faster and smaller, but does not preserve accuracy.

The directly supervised sparse diagnostic reaches 45.10%, 4.81 pp above the distilled student and 4.81 pp below the deployment-path teacher. This suggests a weakness in this teacher-target transfer setup as well as the hashed student representation; it is not a pre-registered H2 pass condition or a general distillation conclusion.

The MiniLM-plus-logistic teacher itself reaches only 49.91% on this held-out set. It is a pinned moderate-capacity teacher candidate, not evidence that a high-performing state-of-the-art teacher was compressed or that production-quality performance was preserved. R25 is a negative transfer screen: this student loses substantially even against this teacher.

## Audit and deviations

The independent verifier rebuilds the source exclusion and deterministic split, checks all five OOF fold assignments, reconstructs the hashed features, independently re-embeds the held-out inputs using the pinned MiniLM assets, checks every student prediction and the teacher's evaluation-only cold-worker predictions, and recomputes the registered confidence intervals. Final audit: **PASS_ONLINE_REPLAY_WITH_RAW_BATCH_CONTEXT_DIVERGENCE**. The verifier SHA-256 is recorded in `independent_audit.json`.

One inference-context mismatch was found and preserved. The initial runner embedded the concatenated train+holdout list, so evaluation examples inherited batch padding from neighboring training examples. The cold deployment measurement embedded only the held-out list. MiniLM outputs under these two batch compositions yield different labels for **214/5,590** examples: the first path reports 50.21% teacher accuracy; the independently replayed deployment-only path reports 49.91%. The primary H2 comparison uses the deployment-only cold path, since it is the measured serving path. No labels, threshold, student weights, or split were changed. This discrepancy is documented rather than averaged away.

The initial independent audit compared the deployment-only teacher output against the mixed-context runner prediction and failed on those 214 rows. The verifier was then corrected to check the deployment output against all five cold-worker predictions, and to report both teacher accuracies and the mismatch count. The corrected audit passes the online path and retains the mismatch as a protocol deviation. See [`AUDIT_HISTORY.md`](AUDIT_HISTORY.md).

Peak RSS values written by the original worker all equal 1,584,160 KiB even though live worker RSS was roughly 430–450 MiB and a separately launched student worker reported 431,508 KiB. The identical child `ru_maxrss` values appear to inherit the parent high-water mark, so **RSS comparison is invalid and excluded from the decision**. H2 still decisively fails the accuracy gate; no memory-equivalence claim is made. A valid method-isolated high-water measurement remains open.

## Hardware and run details

AMD EPYC 9V74 (80-core host; 5 logical CPUs exposed to this execution), Linux x86_64, Python 3.12.14, NumPy 2.3.5, SciPy 1.18.1, scikit-learn 1.8.0, ONNX Runtime 1.32.0, tokenizers 0.23.3. One ONNX/BLAS thread; ONNX CPUExecutionProvider; batch size 32; float32 model inputs/features/weights, float64 L-BFGS internal optimization. Five independent processes per timed method. Each reported path includes Python startup/imports, model or student-weight load, held-out input processing, and prediction; parsing the full source payload to construct the benchmark batch is excluded from elapsed path time. Clock frequency and energy were not measured. Raw timing samples are in `cold_benchmark.json`.

The run is train-only and relation labels are known in both partitions. FewRel/MiniLM pretraining overlap is unknown. This result cannot establish unseen-relation performance, H1, H3, or historical failure causation. It tests one hashed sparse student and one teacher setup; the overall research goal remains **ACTIVE**.

## Post-hoc error diagnostic (hypothesis-generating only)

After the registered H2 decision was frozen, the already-viewed R25 held-out predictions were summarized by relation and paired correctness. This is not a new evaluation, does not change the pass/fail gates, and must not be used to select a model for this split. The serving teacher was correct while the distilled student was wrong on 989 examples; the reverse occurred on 251. The hard-label sparse diagnostic was correct where the distilled student was wrong on 604 examples and wrong where the distilled student was correct on 135. Thus the large student gap is not explained solely by examples the sparse feature map cannot represent: the target-transfer/training procedure is a plausible contributor, while classwise behavior is highly uneven. This motivates a fresh-data experiment comparing direct labels, soft targets, and structurally transferred teacher knowledge under a frozen protocol. The diagnostic also records off-diagonal confusion counts and distinguishes the original mixed-context teacher from the evaluation-only serving teacher. See [`posthoc_failure_analysis.json`](posthoc_failure_analysis.json) and [`analysis script`](../../scripts/analyze_r25_distillation_failures.py). It is post hoc and does not identify a causal mechanism.

## Reproduction

Use the pinned [runner](../../experiments/r25_fewrel_distillation/README.md), [runner source](../../experiments/r25_fewrel_distillation/runner.py), source manifest and requirements lock. Re-run the independent verifier with the local author-distributed train payload and pinned R18 MiniLM assets. Raw archives include only IDs, predictions, outputs, metrics and timings; no sentence payload is committed.
