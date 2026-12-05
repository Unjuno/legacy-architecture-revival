# R25 FewRel attention-free sparse distillation screen

Registered 2026-12-05 before R25 split generation, MiniLM embedding, or training. Status: **EXECUTED; independent deployment-path replay PASS; H2 FAIL for this student/task screen**. This is a train-only development experiment using the author-distributed FewRel training split. Do not access the public validation or hidden test for this screen.

## Question and hypotheses

Can a high-capacity frozen MiniLM classifier teacher transfer enough relation-class information to an attention-free sparse linear student to preserve held-out-source accuracy while reducing complete inference cost?

- **H2 (primary):** on held-out source instances from the official training split, the distilled sparse student is noninferior to the MiniLM teacher within 1 percentage point and has at least 2× lower complete-path latency, with student parameters and isolated peak RSS no greater than the teacher path.
- **H1:** not tested. R25 does not compare alternative representations under a fixed classical executor.
- **H3:** not tested. It does not compare a historical mechanism with a contemporary neural architecture.

This is a feasibility screen on known relation classes, not a blind benchmark. It cannot establish performance on unseen relations or official validation/test data, and it does not prove historical failure causes.

## Data boundary and split

Use only the pinned author `train_wiki.json` bytes under CC BY-SA 4.0. Verify its immutable Git blob and SHA-256 from R24's source manifest. Exclude every source ID used in R22, R23, and R24 before any fit or evaluation; record the sorted exclusion IDs and their hash. Within each of the 64 training relations, order the remaining source IDs by a registered deterministic hash using seed 25012025; assign the first 80% to train and the remainder to held-out evaluation. Freeze this split before feature extraction. No sentence text or redistributable dataset payload may be added to the result archive.

The held-out instances are the only accuracy evaluation set. They share known relation labels with training; report explicitly that class-disjoint/generalization performance is not tested. Any failed or invalid attempt remains separately archived, and the split is never changed after seeing results.

## Frozen systems

1. **Teacher T:** pinned R18 quantized MiniLM ONNX encoder (same immutable model revision as R24) plus a multinomial logistic regression classifier. Fit one teacher head on MiniLM embeddings of the 80% train partition. Evaluate the complete tokenization + encoder + head path on held-out instances.
2. **Student S (distilled):** fixed signed feature hashing of lowercased, marked sentence word n-grams (2–5) and character n-grams (3–5), total 32,768 dimensions; no pretrained or attention-based component at runtime. Produce teacher soft targets for the train partition by five-fold out-of-fold teacher heads, so each training example's target comes from a head that did not fit that example. Fit a sparse multinomial linear model to those soft targets by minimizing mean teacher-to-student cross entropy plus fixed L2 penalty `1e-4`. Freeze optimizer, step limit, tolerance and feature hashing seed in the runner before training. Student inference is hashing + sparse linear scoring + argmax.
3. **Student S-hard diagnostic:** same hashed features and linear model, trained directly on gold labels using the same fixed objective/regularization family. Diagnostic only; it distinguishes teacher transfer from ordinary supervised learning and does not enter H2's pass rule.

No validation-based hyperparameter selection is permitted. Train labels are used only for the teacher heads and the hard-label diagnostic; the distilled student receives OOF teacher probabilities. Record OOF fold assignments and teacher provenance.

## H2 evaluation and decision rule

Measure accuracy on the frozen held-out instances. Use 10,000 stratified paired bootstrap resamples over relation and source ID, seed 25012026, for S−T accuracy difference. Measure five cold-process repetitions per method on the same pinned host and single-thread CPU conditions; include all required runtime work and report complete-path latency, amortized per-instance mean, throughput, and paired complete-path speed ratio T/S. Latency uncertainty is bootstrapped over the five paired cold-run ratios (10,000 draws, seed 25012027), not over source IDs: one total-path timing is observed per run, so source-level latency resampling would invent unobserved measurements. This bootstrap has only five independent run clusters and may therefore be UNCERTAIN. Record startup separately but include model loading in the declared cold-start path. Isolate each method in its own process for peak RSS. Report serialized model bytes (teacher ONNX assets + head; student coefficients + metadata) and exact numeric precision.

- **PASS:** student accuracy difference lower 95% bound is greater than −1 pp; lower 95% bound of complete-path teacher/student speed ratio is at least 2.0; student serialized model bytes and isolated peak RSS are each no greater than teacher.
- **FAIL:** any applicable criterion is demonstrably missed (accuracy upper bound below −1 pp, speed upper bound below 2×, or student model/RSS above teacher).
- **UNCERTAIN:** intervals straddle a gate or evidence is inadequate.
- **NOT_RUN / INVALID:** no H2 decision if source/split integrity, replay, convergence, or measurement procedure fails.

Freeze these criteria before evaluation. Do not read validation or hidden test. The OOF targets, teacher fit, student fit, and inference are offline/online costs respectively; report them separately and do not count teacher inference as part of student runtime. Report all complete-path components and hardware/backend details. No energy claim unless directly measured.

## Reproducibility and falsification

Protocol amendment before execution: latency bootstrap unit corrected from source clusters to paired cold-process repetitions because the preregistered benchmark records a single complete-path timing per run; per-instance quantiles were replaced by amortized means and throughput because the runner uses batched inference, not per-example probes. Accuracy remains source-ID clustered. This is a measurement-unit correction; the decision thresholds are unchanged.

Commit the runner, independent verifier, requirements lock, manifests, and protocol before building the split or extracting representations. Save source ID manifests, OOF fold manifest, probability digests, predictions, timing samples, resource profiles, dependency/environment versions, and report; never save sentence payloads. The independent verifier must recreate source exclusions/split/hash features and independently check all held-out predictions and statistics. Fix thresholds and seeds in source before the run.

**Minimum test:** one frozen source split; teacher OOF targets; one distilled student and hard-label diagnostic; 10,000 paired bootstraps; independent replay; cold-process end-to-end cost on five repeats per system.

**Alternatives and uncertainty:** sparse text features may be inherently insufficient; MiniLM may add no useful signal beyond n-grams; teacher labels may be overconfident or mismatched to the domain; the OOF fitting procedure may understate the final teacher; CPU kernel and tokenization effects can dominate; class-frequency imbalance or pretraining contamination can inflate accuracy; same-class held-out instances do not establish unseen-relation performance. These explanations must not be conflated with proof of a general architectural limit.

## References and provenance

- Han, Xiao et al. “FewRel: A Large-Scale Supervised Few-Shot Relation Classification Dataset with State-of-the-Art Evaluation.” *EMNLP 2018*, DOI: [10.18653/v1/D18-1514](https://doi.org/10.18653/v1/D18-1514), arXiv: [1810.10147](https://arxiv.org/abs/1810.10147). Dataset source, entity-marked examples, and split definition; see paper §§2–3 and dataset repository license.
- Sanh, Victor, Lysandre Debut, Julien Chaumond, and Thomas Wolf. “DistilBERT, a distilled version of BERT: smaller, faster, cheaper and lighter.” arXiv: [1910.01108](https://arxiv.org/abs/1910.01108). General teacher–student motivation; not evidence for R25's task or student.
- Weinberger, Kilian et al. “Feature Hashing for Large Scale Multitask Learning.” *ICML 2009*. DOI: [10.5555/1553374.1553516](https://dl.acm.org/doi/10.5555/1553374.1553516). Sparse hashed feature mapping reference; not evidence of this model's performance.

Overall research goal remains **ACTIVE** regardless of this screen's outcome.

## Post-run result and recorded deviations (2026-12-05)

The full train-only screen produced 22,245 train and 5,590 held-out instances. The soft student converged and all saved student predictions replay. On the actual evaluation-only deployment batch path, the MiniLM teacher is 49.91%, distilled sparse student 36.71%, and directly supervised sparse diagnostic 45.10%. Student−teacher is −13.20 pp (95% CI −14.28 to −12.13), below the −1 pp frozen accuracy floor, so H2 **FAILS** for this student. Student is much faster (teacher/student complete-path ratio 26.26×, paired-run 95% CI 25.57–26.99) and smaller (7.86 MB vs 23.62 MB), but accuracy is not preserved.

Post-run audit deviation: evaluation-only teacher batches differ from the original runner's concatenated train+holdout embedding batches for 214 of 5,590 examples. The deployment-path output is independently reproduced and matches each of the five cold workers; both teacher accuracies and the mismatch count are preserved in the report. The original `ru_maxrss` values from cold workers are invalid for method comparison: every child reported the parent's identical 1,584,160 KiB high-water mark, inconsistent with live RSS and a standalone worker. RSS is excluded from the decision. The accuracy gate alone decisively rejects H2 here. Initial failed verifier attempt, correction and RSS caveat are preserved in [audit history](../results/fewrel_sparse_distillation_20261205_r1/AUDIT_HISTORY.md); all raw predictions and timings remain archived.
