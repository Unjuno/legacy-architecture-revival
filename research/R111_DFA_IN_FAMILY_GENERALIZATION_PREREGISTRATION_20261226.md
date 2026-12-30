# R111: in-family control for four-state DFA structure prediction

Status: **PREREGISTERED / NO R111 TASK DATA GENERATED**. R111 is a new, independently seeded study. R110's opened train/development results are not reused for model fitting, selection, or scoring. Its test data remain ungenerated.

## Rationale and question

R110's direct MLP was nearly exact on its training structures but failed on a development family with a different transition self-loop count. All three fits reached their 80-iteration cap, so topology-family shift and incomplete optimization remain competing explanations. R111 changes only the structure-sampling policy: train, development and test are sampled from the same full topology mixture, with exact target structures disjoint. Does direct generation recover on a fresh in-family split under the same sample count, observations, architecture and training cap?

This is a controlled synthetic inverse problem. It is not natural-language understanding, a pretrained generative model, or a general-purpose architecture claim.

## Hypotheses and estimands

- **H08-R111:** direct MLP output is a canonical, reachable, minimal four-state DFA on at least 95% of test tasks for each seed.
- **H10-R111:** synthetic teacher memberships permit direct structure generation with higher test functional equivalence than same-information classical candidate elimination.
- **H06-R111:** the direct MLP's structure prior improves candidate selection when classical enumeration filters the exact same membership observations.

H08 validity, H10 direct-generation quality and H06 downstream assistance are separate decisions. Even if R111 succeeds, it only tests generalization within a sampled finite grammar.

## Task generation and split

Use the same full 56,014-member grammar of reachable, minimal, canonical, complete four-state DFAs over `{a,b}` defined in R110. Use new dataset seed `991203`. Uniformly sample 5,120 distinct catalog structures without replacement from the entire grammar, then assign 4,096 to train, 512 to development and 512 to test. Sort indices within each split for deterministic row order. Every split samples from the entire topology mixture; exact targets cannot cross splits. No topology family is held out. Use 24 distinct membership observations per task from the same 511 strings of length 0–8, with per-structure RNG derived deterministically from seed and catalog index.

Generate train/development only first. The R111 builder may determine the fixed test indices from the preregistered seed but must not write test rows before an authorizing development gate. Test labels are generated once only after the gate. This split-policy control is distinct from R110's train `self-loops>=2`, dev `self-loops==1`, and test `self-loops==0` policy.

## Fixed systems

Reuse the exact R110 scoring implementation frozen in commit `a1d1223e37bde49db452e67b06ec1578cf7f4013`, runner SHA-256 `418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c`, and dependency pins. No edits to the R110 runner are permitted.

- **A:** full 56,014-structure candidate elimination, choose the lexicographically first structure consistent with the 24 memberships.
- **B:** one-pass MLP direct structure output with the exact R110 representation, decoder, architecture, loss, optimizer and fixed seeds `{17,23,41}`. Maximum 80 iterations; no tuning or repair.
- **C:** the exact R110 model-assisted candidate ranking by Hamming distance from the decoded MLP proposal, with lexicographic tie-breaking.
- **O:** gold structure only for metric computation.

All arms receive the same 24 observations. R111's wrapper generates new tasks and calls the frozen R110 scoring implementation; it must bind both hashes in its records and gate. CPU only, one BLAS/OpenMP thread, FP32 inputs/targets; record fitted coefficient dtype and all environment details. No LLM/API, GPU, paid resource, external compute, or private data.

## H/T/D/C/U and decision rules

- **H:** On a fresh random split with all self-loop families represented in every split, B is valid and recovers more functions than A; C improves A by injecting B's learned structural prior.
- **T:** Commit the protocol, R111 split builder, audit wrapper and frozen scorer references before data generation. Create train/dev only; fit the three fixed seeds and compare A/B/C. The R110 gate condition remains exact: authorize test scoring only when all three fits finish and either mean B validity is at least 0.90 or mean C equivalence gain over A is nonnegative. If false, test file is not created. If true, freeze/commit dev models/results/gate and scorer hashes, then generate the 512 test tasks once. Independently verify data split membership, grammar validity, candidate counts, predictions, functional equivalence and bootstrap statistics.
- **D:** On test, H08 PASS requires B grammar-validity ≥0.95 for each seed. H10 PASS requires H08 validity and, for every seed, a paired task-bootstrap 95% CI lower bound for B−A functional-equivalence >0. H06 PASS requires, for every seed, C−A CI lower bound >0 and C valid on all tasks. If an upper bound is ≤0, that contrast FAILS; otherwise unresolved intervals are UNCERTAIN. Use 10,000 paired task resamples, PCG64 seed `20261226`. Confirmation remains NOT_RUN if the dev gate fails.
- **C:** Random split still permits memorization of target-specific mapping; 24 membership examples can remain ambiguous; multi-output MLP and canonical state labels can cause mismatch; all fits may still be under-converged; same grammar gives the classical arm an explicit candidate universe; seed results share task cases and are not independent samples.
- **U:** one finite grammar, one fresh random split and three training seeds. The 512 test structures are the task-bootstrap unit; seeds are reported individually. No claims outside this grammar, and no historical cause is inferred. Energy unmeasured.

## Cost, limits and freeze sequence

Reuse the R110 route-cost procedure: full input encoding and decoder for B, candidate filtering for A, and model plus filtering/ranking for C. On test, warm each route on 20 inputs and record five per-task batch-one rounds, raw latency, median/p95, throughput, per-model bytes, grammar cache bytes and whole-process peak RSS. Separate data generation and fit costs from inference. Test scoring cap is 1,800 process CPU-s and 1 GiB peak RSS; one-thread train/dev cap is also 1,800 CPU-s and 1 GiB. Preserve partial files and stop on cap. No energy meter is available.

1. Commit this protocol, builder, dependency/scorer hash binding and independent verification code before generating R111 task rows.
2. Generate only train/development and run the registered screen.
3. Commit the dev gate. Only when true, create and score test data once.
4. Preserve all artifacts and do not tune on test.

The R111 wrapper must refuse any existing output path rather than overwrite artifacts. Exact commands and raw data are saved in the result attempt directory. R110 remains unchanged, and no R110 test data may be generated.

## Implementation binding and reproduction commands

- Builder/scorer wrapper: `experiments/faustus_minimal/dfa_reconstruction/r111_random_in_family.py`.
- Independent data audit: `scripts/verify_r111_random_in_family.py`. It imports only the R110 audit helper for independent grammar/equivalence routines, never the experiment runner.
- Frozen scorer: `experiments/faustus_minimal/dfa_reconstruction/r110_family_generalization.py`, SHA-256 `418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c`.
- Dependencies: `experiments/faustus_minimal/dfa_reconstruction/r110-requirements.txt`, SHA-256 `3eb06873f6ab6e2e324a4f8ebb237fe0813d57d300127e01a6f3658c69f6714d`.
- Python 3.12; NumPy 2.3.5; scikit-learn 1.8.0; SciPy 1.17.0; joblib 1.5.3; threadpoolctl 3.6.0.

Commands (run from repository root; replace the attempt directory with a new, non-existing path):

```sh
python experiments/faustus_minimal/dfa_reconstruction/r111_random_in_family.py build-dev --out results/r111_random_in_family_attempt001/train_dev.json
python scripts/verify_r111_random_in_family.py --data results/r111_random_in_family_attempt001/train_dev.json --out results/r111_random_in_family_attempt001/data_audit.json
python experiments/faustus_minimal/dfa_reconstruction/r111_random_in_family.py run-dev --data results/r111_random_in_family_attempt001/train_dev.json --out-dir results/r111_random_in_family_attempt001
```

The final command writes the gate. Only if `authorized_test` is true, use:

```sh
python experiments/faustus_minimal/dfa_reconstruction/r111_random_in_family.py build-test --gate results/r111_random_in_family_attempt001/dev_gate.json --out results/r111_random_in_family_attempt001/test.json
python scripts/verify_r111_random_in_family.py --data results/r111_random_in_family_attempt001/test.json --out results/r111_random_in_family_attempt001/test_data_audit.json
python experiments/faustus_minimal/dfa_reconstruction/r111_random_in_family.py run-test --data results/r111_random_in_family_attempt001/test.json --gate results/r111_random_in_family_attempt001/dev_gate.json --dev-results results/r111_random_in_family_attempt001/dev_results.json --out-dir results/r111_random_in_family_attempt001
```

Pre-data checks completed: Python byte-compilation, CLI help, whitespace validation and frozen R110 runner hash check. No R111 task rows have been generated at preregistration time.
