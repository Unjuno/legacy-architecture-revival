# R113 function-table prior — attempt001

**Disposition: `DEVELOPMENT_SCREEN_GATE_FALSE; TEST_NOT_GENERATED`.** The frozen protocol and source were committed before task generation (`aab2122`). The fixed development split was fitted for all three seeds and independently audited. The registered 0.90 mean table-accuracy gate failed (observed 0.70766), so the test rows and labels were never written. Do not interpret these development estimates as confirmation.

## Question and conditions

R113 compares a direct structure MLP (B), a finite membership-table MLP (T), a classical kNN table prior (K), exhaustive lexicographic candidate selection (A), and candidate selection ranked by T or K (C-T/C-K). The full DFA grammar and 24 observed labels are shared by the candidate-selection routes. T and K use the same 4,096 synthetic training-task tables. No pretrained generative model, external API, GPU, or inference-time teacher was used. This is an artificial finite-domain structural reconstruction study; it does not test natural-language generation or establish a general architecture advantage.

## Development results (512 tasks, paired by task; 3 fixed model seeds)

|Seed|B valid|B table bit accuracy|T table bit accuracy|K table bit accuracy|A exact language|C-T exact language|C-K exact language|T−B bit accuracy paired 95% CI|C-T−C-K paired 95% CI|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|17|307/512 (60.0%)|53.82%|70.69%|68.40%|45.70%|49.02%|47.27%|[15.35, 18.43] pp|[−1.56, 5.08] pp|
|23|298/512 (58.2%)|53.29%|70.89%|68.40%|45.70%|49.02%|47.27%|[16.11, 19.09] pp|[−1.17, 4.88] pp|
|41|314/512 (61.3%)|55.67%|70.72%|68.40%|45.70%|47.27%|47.27%|[13.58, 16.57] pp|[−2.93, 2.93] pp|

Mean T table bit accuracy is **70.77%**, below the frozen 90% gate. T beats B descriptively on the finite membership target in all three seeds, with positive development paired intervals; this is an H1 development signal only. It does not establish H1 on the unopened test. Mean exact-language rates are A 45.70%, C-T 48.44%, C-K 47.27%; the per-seed C-T−C-K intervals include zero, so the development data do not resolve the registered one-point noninferiority requirement. C-T−A lower bounds also do not strictly exceed zero across seeds. The fixed gate was correctly `authorized_test=false`: it required both mean T bit accuracy at least 0.90 and mean C-T equivalence no lower than C-K.

Direct structure B generated valid grammar members for only 58.2–61.3% of dev cases and had zero exact functional equivalences per seed, despite 53.3–55.7% bit accuracy. This demonstrates a distinction between target-table prediction and reconstructing a grammar-valid structure on this synthetic screen; it does not diagnose historical failure.

## Cost observed

The complete three-seed development fit/score process used 583.02 process CPU-s, peak RSS 372,812 KiB, Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, Intel Xeon Platinum 8573C, five visible CPUs, with BLAS/OpenMP thread caps set to one. Model fit wall times were 6.52–7.51 s for B and 9.05–10.85 s for T. Warmed batch-one medians (microseconds) were: A 54.0–54.7, B 208.6–217.0, T 122.3–129.4, K 30,403–31,523, C-T 421.2–435.8, C-K 30,870–31,800. These are measurements from this virtualized host and this implementation; they are not a hardware-independent architecture comparison. KNN full training-table input+target storage was 3,408,866 bytes; T model files were 2,768,083 bytes each, excluding code and task input. Full-path, offline and representation byte details are in `summary.json` and `dev_results.json`. Energy was not measured.

The C-T route was faster than C-K in this measured route because K performs a full training-set neighbor search per task. That does not prove C-T is a better overall choice: T paid offline fitting, had uncertain function-equivalence advantage, and the frozen accuracy gate failed. Candidate filtering/scoring remains in both. No break-even claim is made.

## Integrity and preserved failures

- `independent_audit.json`: `PASS_R113_DATA_AND_OUTPUT_AUDIT`; independently verifies all 5,120 train/dev input rows and all prediction outputs.
- `dev_gate.json`: `authorized_test=false`; generated only after audit pass. No `test.json` exists.
- `run_attempt001.txt` and `run_attempt002.txt`: preserved runner refusals from trying pre-existing output directories; no model fitting occurred in those attempts.
- `audit_attempt001.txt`: preserved initial independent-verifier indexing defect; verifier-only repair committed as `e9591bd`, followed by passing audit.
- `train_dev.json`, per-seed raw predictions, model files, raw timing samples and complete runner output remain unchanged.

## Reproduction

From repo root, Python environment with the recorded NumPy/scikit-learn versions and thread caps:

```sh
python experiments/faustus_minimal/dfa_reconstruction/r113_function_table_prior.py build-dev --out results/r113_function_table_prior_20261226_attempt001/train_dev.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 R113_REGISTERED_COMMIT=aab2122 python experiments/faustus_minimal/dfa_reconstruction/r113_function_table_prior.py run-dev --data results/r113_function_table_prior_20261226_attempt001/fit001/run001/train_dev.json --out-dir results/r113_function_table_prior_20261226_attempt001/fit001/run001
python scripts/verify_r113_function_table_prior.py --data results/r113_function_table_prior_20261226_attempt001/fit001/run001/train_dev.json --dev-results results/r113_function_table_prior_20261226_attempt001/fit001/run001/dev_results.json --out results/r113_function_table_prior_20261226_attempt001/fit001/run001/independent_audit.json
python experiments/faustus_minimal/dfa_reconstruction/r113_function_table_prior.py authorize-test --data results/r113_function_table_prior_20261226_attempt001/fit001/run001/train_dev.json --dev-results results/r113_function_table_prior_20261226_attempt001/fit001/run001/dev_results.json --audit results/r113_function_table_prior_20261226_attempt001/fit001/run001/independent_audit.json --out results/r113_function_table_prior_20261226_attempt001/fit001/run001/dev_gate.json
```

The first line is the original protocol command, but its registered output directory is now occupied and must not be rerun as-is. The archived train/dev payload is authoritative for this attempt. Use a fresh attempt directory for a full replay. Verify archived files with `sha256sum -c results/r113_function_table_prior_20261226_attempt001/SHA256SUMS`.

## Hypothesis disposition

- H1-R113: **positive exploratory development signal; confirmation NOT_RUN** (gate false).
- H2-R113/H06: **UNCERTAIN development evidence; confirmation NOT_RUN**. C-T−C-K paired intervals span zero and the C-T−A intervals do not clear the strict positive gate.
- H3: **NOT_RUN**. No classical-vs-lightweight-model superiority adjudication.
- H08/H10: **bounded development screen only**; direct structural reconstruction remains poor and table-to-structure transfer is not established beyond these tasks.

Next: keep R113 test closed. For a fresh registered cycle, improve the output inductive bias or use a smaller task-appropriate target representation, with an independent non-neural control using the same complete tables and exact-information accounting. Do not tune R113 on this viewed development set.

## Post-hoc train-only diagnostic

After the dev gate was false, the saved B/T models were evaluated on their own 4,096 training tasks. This is explicitly post-hoc resubstitution, not held-out evidence and not a rescue of the failed gate. B recovered 4,077–4,082 exact canonical structures and had 99.90–99.93% finite membership accuracy on train, but only 53.29–55.67% membership accuracy and 0 exact functions on dev. T achieved 88.73–88.82% train bit accuracy, with only 4–6 exact 511-bit tables; dev accuracy was 70.69–70.89%. The per-string majority table baseline was 49.81% on dev.

This shows two different failure shapes on this split: direct structure B has a large train-to-dev drop; table predictor T does not fit even its training tables to the 90% authorization threshold. Therefore R113's gate miss cannot be attributed to generalization alone. Under-optimization, multi-output capacity/optimization, and the sampled task distribution remain alternatives; this diagnostic does not distinguish them causally. No hyperparameters, model weights, thresholds, or test rows were changed. Exact output and model hashes are in `fit001/run001/posthoc_train_diagnostic.json`; reproduce with `scripts/r113_posthoc_train_diagnostic.py`.
