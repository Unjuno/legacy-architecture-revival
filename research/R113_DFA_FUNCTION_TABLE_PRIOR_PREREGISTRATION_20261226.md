# R113: function-table prediction as a prior for classical DFA selection

Status: **PREREGISTERED / NO R113 TASK ROWS GENERATED**. R113 uses a new random split and seed; no R110/R111 task rows are reused. The R111 test split remains ungenerated.

## Question and scope

R109–R112 found that direct canonical DFA output does not transfer to held-out observations, even when the 24 observed labels uniquely identify a DFA. R113 changes the predicted representation: a small MLP predicts the 511 membership labels of the finite string universe, then a fixed classical enumerator filters all DFAs consistent with the 24 observations and ranks them by the learned function probabilities. This asks whether predicting the function and letting the classical executor recover structure works better than predicting structure slots directly.

The learned target is a finite membership table over all binary strings of length 0–8, not an arbitrary-language representation. The MLP has no pretrained weights, attention, external API, or test-time teacher. This is an artificial inverse problem and cannot establish natural-language performance, general architecture superiority, or historical failure causes.

## Hypotheses kept separate

- **H1-R113 (representation):** with the same task inputs, synthetic training tasks, hidden architecture and optimizer, predicting the finite membership table (T) yields higher held-out finite-domain membership accuracy than predicting canonical DFA structure and simulating it (B).
- **H2-R113 / H06 (transfer):** T's probabilities, passed into a fixed DFA candidate filter, preserve or improve exact language recovery compared with a non-neural k-nearest-neighbor table prior (K) trained from exactly the same offline task examples, and can reduce complete-path cost.
- **H3:** not adjudicated by this cycle. A (classical lexicographic elimination) and B (direct structure MLP) are descriptive classical/lightweight references; R113 does not claim a classical efficiency win.
- **H10 scope:** all training tables come from a classical synthetic teacher; finite-table accuracy and exact candidate-selected language recovery are reported separately. No inference beyond the finite domain is attributed to T alone.

## Task generation and split

Use the R110 runner's exhaustive grammar implementation, frozen SHA-256 `418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c`, of 56,014 reachable, minimal, canonical, complete four-state DFAs over `{a,b}`. Start from dataset seed `1132026`; for offsets 0,1,…, sample 5,120 distinct structures without replacement using `random.Random(1132026+offset)`, allocate 4,096 train, 512 development and 512 test, and choose the first offset for which every nonempty self-loop-count family (0–5) appears in every split. Sort indices within each split and record the chosen offset. This is uniform sampling conditioned on the preregistered family-coverage constraint; exact target structures remain disjoint. Each task has 24 distinct membership observations sampled from the 511 strings of length 0–8 by a deterministic per-catalog-index RNG keyed to base seed `1132026`. Generate only train/development before the gate. The test rows and labels are not written unless the gate passes.

For each training task, derive the 511-bit target table from its classical DFA. T and K receive the same 4,096 task inputs and complete target tables. B receives the same inputs and canonical DFA targets. A uses the full grammar and the current task's 24 observations only.

## Systems

- **A:** exhaustive candidate elimination; choose the lexicographically first consistent DFA.
- **B:** R110's direct structure output MLP, freshly fit on R113 train tasks using hidden widths 128/64, ReLU, Adam, alpha 1e-4, batch 128, learning rate 1e-3, max 80 iterations, seeds 17/23/41. Decode the 8 transitions and accepting mask as in R110; no repair.
- **T:** MLP with the same input encoding, hidden widths, activation, optimizer, regularization, batch, iteration cap and seeds as B, but 511 membership outputs. Clip outputs to `[1e-6, 1−1e-6]` only for probabilistic scoring; threshold 0.5 for the direct-table bit metrics.
- **K:** classical kNN table predictor over the same 4,096 training inputs and full target tables. Use k=8, uniform weights. Distance is symmetric difference of the sets of `(word_id,label)` observations; ties break by ascending training catalog index. Predict each word's probability as the mean target bit among the eight selected tasks. No tuning.
- **C-T / C-K:** filter the same full grammar using the current 24 observations; for each consistent DFA, compute summed binary cross-entropy against T or K probabilities on only the 487 unobserved words; choose minimum score, ties by lexicographic grammar order. Both outputs are complete grammar members and exactly fit observed labels by construction.
- **O:** gold target for metrics only.

All learned and neighbor routes use CPU, one BLAS/OpenMP thread and FP32 model inputs/targets. Record convergence warnings, dtype, model bytes, memory, per-route timing and the K training-table storage. Offline table construction and model fitting are reported separately from inference. Test-time external model calls are zero.

## H/T/D/C/U and gate

- **H:** as H1 and H2 above; the membership table may transfer useful function knowledge into a fixed classical candidate selector more effectively than direct DFA slots or a classical kNN prior.
- **T:** commit the protocol, builder, fit/score runner and independent verifier before generating data. Build train/dev only. Fit B and T for all three fixed seeds; score A, B, T, K, C-T and C-K. Verify the new split, complete grammar, table labels, candidate sets, every prediction and bootstrap calculations independently.
- **Development gate:** authorize one test generation only if all six B/T seed fits finish, mean T finite-domain bit accuracy is at least 0.90, and mean C-T exact-language equivalence is no lower than mean C-K. If false, do not create test rows.
- **D / H1:** on test, per seed, task-paired 95% bootstrap CI lower bound for T−B mean per-task 511-string bit accuracy must exceed 0. H1 fails if any seed's upper bound is ≤0; otherwise unresolved is UNCERTAIN.
- **D / H2:** C-T versus C-K exact-language difference must have a per-seed paired 95% CI lower bound ≥−0.01 (one percentage point noninferiority margin); complete-path batch-one median speedup C-K/C-T must be ≥2 for every seed. Report process peak RSS, MLP bytes and K retained table/input bytes as resource outcomes, but do not use the aggregate process peak as a per-arm memory gate. This tests only this finite synthetic route.
- **D / H06:** C-T versus A paired 95% CI lower bound for exact-language equivalence must be >0 for every seed. If any upper bound ≤0, FAIL; otherwise unresolved is UNCERTAIN.
- Use 10,000 paired task bootstraps, PCG64 seed `113202612`. Seeds share task cases and are reported separately. No pooled seed inference.
- **C:** finite domain may omit distinguishing strings longer than 8; KNN may be weak due sparse observation overlap; output table labels provide 511 supervised bits per training task; MLP under-convergence and calibration can dominate; A has the complete grammar but not the offline task examples; KNN storage/search is a classical cost; candidate selector incurs grammar filtering for all C arms.
- **U:** one synthetic grammar, one fresh random split, three model seeds, one fixed k and one fixed scoring rule. No claims beyond these task distributions. Energy is unmeasured. Test selection remains gated.

## Full-path cost and freeze sequence

Time data/table generation, B/T fitting, K table preparation, and task-time execution separately. For batch-one routes, include input encoding, B or T inference, K neighbor search, finite-table scoring, full grammar candidate filtering, candidate ranking and DFA output. Warm each route on 20 tasks; collect five per-task rounds, raw latency, median/p95 and throughput. Report serialized B/T bytes, K train-input/table bytes, the 56,014×511 grammar outcome-table bytes, and whole-process peak RSS. One process, one thread; cap train/dev and test scoring at 1,800 CPU-s and 1 GiB RSS.

1. Commit the exact protocol, implementation and independent verifier.
2. Generate train/development, run all fixed conditions, audit and decide the dev gate.
3. If authorized, commit models/dev outputs/gate, then generate and score the test once.
4. Preserve all failures. Do not tune any parameter or rule on R113 development/test outcomes.

Run from repository root, replacing `attempt001` only with a fresh directory if it already exists:

```sh
python experiments/faustus_minimal/dfa_reconstruction/r113_function_table_prior.py build-dev \
  --out results/r113_function_table_prior_20261226_attempt001/train_dev.json
python experiments/faustus_minimal/dfa_reconstruction/r113_function_table_prior.py run-dev \
  --data results/r113_function_table_prior_20261226_attempt001/train_dev.json \
  --out-dir results/r113_function_table_prior_20261226_attempt001
python scripts/verify_r113_function_table_prior.py \
  --data results/r113_function_table_prior_20261226_attempt001/train_dev.json \
  --dev-results results/r113_function_table_prior_20261226_attempt001/dev_results.json \
  --out results/r113_function_table_prior_20261226_attempt001/independent_audit.json
python experiments/faustus_minimal/dfa_reconstruction/r113_function_table_prior.py authorize-test \
  --data results/r113_function_table_prior_20261226_attempt001/train_dev.json \
  --dev-results results/r113_function_table_prior_20261226_attempt001/dev_results.json \
  --audit results/r113_function_table_prior_20261226_attempt001/independent_audit.json \
  --out results/r113_function_table_prior_20261226_attempt001/dev_gate.json
```

Only if `dev_gate.json` authorizes test:

```sh
python experiments/faustus_minimal/dfa_reconstruction/r113_function_table_prior.py build-test \
  --gate results/r113_function_table_prior_20261226_attempt001/dev_gate.json \
  --out results/r113_function_table_prior_20261226_attempt001/test.json
python experiments/faustus_minimal/dfa_reconstruction/r113_function_table_prior.py run-test \
  --data results/r113_function_table_prior_20261226_attempt001/test.json \
  --gate results/r113_function_table_prior_20261226_attempt001/dev_gate.json \
  --dev-results results/r113_function_table_prior_20261226_attempt001/dev_results.json \
  --out-dir results/r113_function_table_prior_20261226_attempt001/test
python scripts/verify_r113_function_table_prior.py \
  --data results/r113_function_table_prior_20261226_attempt001/test.json \
  --train-dev results/r113_function_table_prior_20261226_attempt001/train_dev.json \
  --test-results results/r113_function_table_prior_20261226_attempt001/test/test_metrics.json \
  --gate results/r113_function_table_prior_20261226_attempt001/dev_gate.json \
  --out results/r113_function_table_prior_20261226_attempt001/test/independent_audit.json
```

R113 tests H1 and a narrow H2/H06 transfer route; it does not complete the overall research objective.
