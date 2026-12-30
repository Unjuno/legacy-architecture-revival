# R111 random in-family DFA structure study — attempt001

**Status: `DEV_GATE_FAIL_TEST_NOT_RUN`.** R111 reuses R110's frozen scorer, but samples train, development and test targets uniformly from the same full topology mixture. The predeclared development gate was false, so no test rows were written and no confirmation metric is claimed.

## Question and scope

R110's three MLP seeds nearly memorized their training structures but failed on a held-out self-loop family; every fit also hit its 80-iteration cap. R111 changes only the split policy and task seed. This asks whether the observed development failure persists when exact target structures are disjoint but topology families are mixed across splits. This is a synthetic four-state DFA inverse problem, not natural-language processing or evidence of a general limit of direct structure generation.

The 56,014-member grammar contains reachable, minimal, canonical, complete DFAs with two symbols and four states. Train/dev/test allocation is a uniform sample without replacement using Python `random.Random(991203)`, split 4096/512/512. Each task exposes 24 membership observations from 511 strings. A is exhaustive candidate elimination with lexicographic selection. B is the frozen R110 MLP direct decoder. C uses that same MLP output to rank candidates consistent with the same task observations. O is the target used only for metric computation. **At task time, all arms see the same 24 observations and grammar; B/C also carry an offline prior fit to the 4,096 training structures, which A does not use.** This is the registered system-pipeline contrast, not a comparison under equal total historical information. Future H10 studies should give classical A a preregistered way to use the same offline examples, or explicitly measure the amortized cost/value of the learned prior.

## Development results (512 tasks; test not generated)

|Seed|A equivalent|B valid|B observed fit|B equivalent|C equivalent|C−A paired 95% CI|
|---:|---:|---:|---:|---:|---:|---:|
|17|259/512 (50.59%)|302/512 (58.98%)|2/512|1/512 (0.20%)|251/512 (49.02%)|−4.88 to +1.95 pp|
|23|259/512 (50.59%)|276/512 (53.91%)|2/512|0/512|247/512 (48.24%)|−5.66 to +0.98 pp|
|41|259/512 (50.59%)|290/512 (56.64%)|2/512|0/512|242/512 (47.27%)|−6.64 to 0.00 pp|

Mean B grammar validity is **56.51%**, below the fixed 90% development authorization threshold. Mean C−A functional-equivalence difference is **−2.41 percentage points**. Both conditions for opening test are false. Independent audit recomputed all 56,014 grammar members, split membership, observations, candidate counts, A/B/C predictions, validity, observed fit, functional equivalence and paired bootstrap intervals. Audit status: `PASS_R111_DATA_AUDIT` and the imported independent output audit reports `PASS_R110_OUTPUT_AUDIT` (the name reflects its shared audit helper, not an R110 dataset).

## Hypothesis disposition

- **H08 (direct valid structure):** development screen fails the frozen authorization condition; test threshold/confirmation **NOT_RUN**.
- **H10 (direct generation vs same-information classical selection):** development is strongly unfavorable to B (0–1/512 equivalent vs 259/512 for A), but registered held-out confirmation **NOT_RUN**. Do not promote this dev contrast to a test result.
- **H06 (learned proposal transferred into classical selection):** C is below A for all three seeds; paired intervals do not show a positive gain. The screen fails to authorize confirmation; H06 remains **NOT_CONFIRMED**.
- This does not identify historical causes or separate representational limits from inadequate optimization. All three fits reached the 80-iteration cap and emitted convergence warnings.
- Because B/C use offline training structures that A does not consume, the negative result cannot be read as a strictly equal-total-information algorithm comparison. It does show that the registered learned-prior pipeline did not improve task-time structure selection on this development split.

## Post-hoc diagnostics (development data only)

After the fixed gate, the existing fitted models were evaluated on their own 4,096 training tasks without refit. Exact canonical structures were recovered for 4,069/4,096, 4,082/4,096 and 4,082/4,096 (seeds 17/23/41); observed memberships were fit on 4,072, 4,082 and 4,083. This is near-exact resubstitution but poor development transfer, not evidence that a longer fit would solve transfer.

Development candidate sets had median size 2 (range 1–1,198); 179/512 tasks had exactly one grammar candidate consistent with the 24 observations. Every seed's direct output fit **0/179** of those uniquely identifiable observation sets. This shows ambiguity alone cannot explain the MLP's failure to recover those examples. It still does not identify whether the cause is the input representation, canonical label parameterization, objective, optimization/generalization, or implementation. These post-hoc summaries are descriptive; they do not reopen the gate or authorize test generation. Raw train output is in `posthoc_training_fit.json`.

## Cost and execution environment

Python 3.12.14; NumPy 2.3.5; scikit-learn 1.8.0; SciPy 1.17.0; joblib 1.5.3; threadpoolctl 3.6.0. Intel Xeon Platinum 8573C; one BLAS/OpenMP thread; batch size 1; float32 input and target arrays; all model coefficient arrays are float32. The runner took **23.848 s wall / 23.801 process CPU-s**, peak process RSS **306,840 KiB**. Catalog construction took 0.979 s and outcome table construction 1.772 s (28,623,154 bytes). Fits took 6.494, 6.429 and 6.453 s for seeds 17, 23 and 41. Each model occupies 2,274,023 bytes. No inference latency/throughput or serving peak memory was measured because the gate closed before test scoring. Energy is unmeasured. No pretrained model, LLM/API, GPU or external compute was used.

## Reproduction

Run from the repository root with the preregistered source commit `3716826` and the pinned dependencies in `experiments/faustus_minimal/dfa_reconstruction/r110-requirements.txt`:

```sh
python experiments/faustus_minimal/dfa_reconstruction/r111_random_in_family.py build-dev \
  --out results/r111_random_in_family_20261226_attempt001/train_dev.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
R110_REGISTERED_COMMIT=3716826 \
python experiments/faustus_minimal/dfa_reconstruction/r111_random_in_family.py run-dev \
  --data results/r111_random_in_family_20261226_attempt001/train_dev.json \
  --out-dir results/r111_random_in_family_20261226_attempt001
python scripts/verify_r111_random_in_family.py \
  --data results/r111_random_in_family_20261226_attempt001/train_dev.json \
  --dev-results results/r111_random_in_family_20261226_attempt001/dev_results.json \
  --out results/r111_random_in_family_20261226_attempt001/independent_audit.json
python scripts/analyze_r110_training_fit.py \
  --train-dev results/r111_random_in_family_20261226_attempt001/train_dev.json \
  --dev-results results/r111_random_in_family_20261226_attempt001/dev_results.json \
  --out results/r111_random_in_family_20261226_attempt001/posthoc_training_fit.json
```

The data-only audit was run before training and is retained as `data_audit.json`; the combined audit above was run after scoring. The last command is a post-hoc resubstitution diagnostic, not a refit. Rerunning the scorer needs a fresh output directory because the runner refuses overwrites. No test-generation command was run. The raw task data, per-seed prediction rows, fitted models, dev gate and independent audit are retained here. `SHA256SUMS` binds every result file except itself.

## Next step

The random in-family control does not rescue R110's direct or assisted structure output. A useful next experiment must change a declared modeling factor under a new protocol—such as a permutation-invariant/structured loss or ambiguity-aware candidate-set prediction—and retain a classical same-information baseline. First separate convergence from the canonical multi-output target representation with a training-only diagnostic on this already-open development data; do not create or score either R110 or R111 test data.
