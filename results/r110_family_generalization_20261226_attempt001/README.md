# R110 four-state DFA family generalization — attempt001

**Status: `DEV_GATE_FAIL_TEST_NOT_RUN`.** The registered zero-self-loop test family was not generated. The development gate refused to authorize it, and a fail-closed probe confirmed no test file was created. This is a completed development-screen cycle, not a confirmatory test result.

## Registered design and execution

Commit `a1d1223e37bde49db452e67b06ec1578cf7f4013` froze the protocol, runner, dependency pins and independent verifier before task-data generation. The deterministic synthetic teacher grammar contains 56,014 reachable, minimal, canonical four-state binary DFAs. The generator created 4,096 train tasks from structures with at least two self-loops and 512 development tasks with exactly one self-loop, each with 24 sampled membership observations. The zero-self-loop test family (8,486 grammar structures, 512 planned samples) was not written to disk. Train and development target structures are disjoint. The independent data/output verifier passed and recomputed the grammar, exact candidate counts, direct outputs, candidate-assisted outputs, observed-fit, validity, functional equivalence and paired intervals.

## Development results

|Seed|A classical equivalence|B direct valid|B observed fit|B equivalent|C assisted equivalent|C−A paired 95% CI|
|---:|---:|---:|---:|---:|---:|---:|
|17|216/512 (42.19%)|287/512 (56.05%)|1/512|0/512|223/512 (43.55%)|−1.95 to +4.69 pp|
|23|216/512 (42.19%)|281/512 (54.88%)|1/512|0/512|209/512 (40.82%)|−4.88 to +2.15 pp|
|41|216/512 (42.19%)|302/512 (58.98%)|3/512|0/512|213/512 (41.60%)|−3.72 to +2.54 pp|

The direct MLP's mean grammar-valid rate is 56.64%, below the development authorization threshold 90% (and far below the test H08 criterion of 95%). B has zero functional-equivalence cases on development. C is valid by construction but does not reliably improve on A; every paired interval includes zero. The predeclared rule therefore sets `authorized_test=false`. The runner's test-generation command was then invoked with this false gate; it exited with the expected refusal and did not create the requested `/tmp` test file. No test labels or outputs were evaluated.

## Post-hoc training-side diagnostic

After the gate closed, a separately labeled resubstitution diagnostic loaded the already-fitted models and evaluated their 4,096 training tasks. It did not refit or tune them and did not access test data. Exact target structure matches were 4,078/4,096, 4,084/4,096, and 4,087/4,096 for seeds 17/23/41; grammar-valid outputs were 4,093, 4,093 and 4,094; observed-query fit was 4,083, 4,085 and 4,088. This sharply contrasts with only 1–3/512 observation-fit predictions in development and is compatible with failure to transfer to the held-out self-loop family. However, all three fits reached the 80-iteration cap and emitted `ConvergenceWarning`; additional optimization remains a competing explanation. Neither cause is identified, and no general limitation of direct generation follows.

## Hypothesis disposition

- **H08-R110:** `FAIL_ADEQUACY_DEV`; direct output validity is below the frozen development gate. Confirmation `NOT_RUN`.
- **H10-R110:** confirmation `NOT_RUN_AFTER_DEV_GATE_FAILURE`; development B equivalence is 0/512 for each seed and paired B−A intervals are negative. No held-out test-family claim is made.
- **H06-R110:** development `UNCERTAIN_NO_RELIABLE_GAIN`; candidate-assisted C−A intervals all cross zero. Confirmation `NOT_RUN`.
- **H1/H2/H3 and historical-cause hypotheses:** not tested by this cycle.

## Cost and environment

Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, CPU Intel Xeon Platinum 8573C, five visible CPUs, BLAS/OpenMP limited to one thread, float32 feature/target arrays and model coefficient dtype recorded. All three fixed 80-iteration fits completed; fit time was 6.595, 6.675 and 7.254 s. Full train/dev runner phase was 24.319 s wall / 24.258 process CPU-s, peak process RSS 292,384 KiB. Grammar construction took 0.618 s; membership outcome table construction 1.709 s and 28,623,154 bytes. Each serialized model is 2,274,023 bytes. Test inference latency, throughput, test-path memory and energy are **not measured** because the gate did not open. No pretrained model, LLM, API, GPU or external compute was used.

## Reproduction

```bash
python experiments/faustus_minimal/dfa_reconstruction/r110_family_generalization.py build-dev \
  --out /tmp/r110-replay/train_dev.json
python scripts/verify_r110_family_generalization.py \
  --train-dev /tmp/r110-replay/train_dev.json \
  --out /tmp/r110-replay/data_audit.json
R110_REGISTERED_COMMIT=a1d1223e37bde49db452e67b06ec1578cf7f4013 python \
  experiments/faustus_minimal/dfa_reconstruction/r110_family_generalization.py run-dev \
  --data /tmp/r110-replay/train_dev.json \
  --out-dir /tmp/r110-replay/dev
python scripts/verify_r110_family_generalization.py \
  --train-dev /tmp/r110-replay/train_dev.json \
  --dev-results /tmp/r110-replay/dev/dev_results.json \
  --out /tmp/r110-replay/dev/independent_audit.json
python scripts/analyze_r110_training_fit.py \
  --train-dev /tmp/r110-replay/train_dev.json \
  --dev-results /tmp/r110-replay/dev/dev_results.json \
  --out /tmp/r110-replay/dev/posthoc_training_fit.json
```

All saved model outputs and failures are preserved. The data and result files have an attempt-level checksum manifest. Next, preregister a distinct in-family random structure split to test whether the topology-family shift explains this candidate's development failure. Do not generate or score R110 test data.
