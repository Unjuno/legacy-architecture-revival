# R117: replicate table-data diversity and test downstream DFA transfer

Status: **PREREGISTERED; NO R117 TASK ROWS GENERATED**.

## Scope

R116 found a finite-table accuracy gain from more distinct training DFAs at matched minibatch updates and target presentations. R117 uses a new task seed and split to replicate that contrast, and tests whether the change reaches a fixed classical DFA candidate selector's exact-language equivalence. It compares 2,048 unique training tables for 320 epochs against 8,192 unique tables for 80 epochs; each fit has 5,120 minibatch updates and 655,360 target presentations. A 4,096/160 intermediate diagnostic is omitted to keep the confirmatory contrasts and compute focused.

No pretrained generator or external model is used. This is a synthetic finite-language study; it cannot establish a historical cause, natural-language acquisition, or family-wide H3. There is no test split in this diagnostic.

## H/T/D/C/U

- **H1-R117 / H03 replication:** under the matched nominal update/presentation budget, 8,192 unique task tables improve dev 511-bit accuracy over 2,048 by at least 1 percentage point in each seed, with paired 95% CI lower bound above zero and CPU fit ratio within ±20% for every seed.
- **H06-R117 (downstream transfer):** the high-diversity table predictor, passed into the same fixed DFA candidate filter/ranker, improves exact-language equivalence over the low-diversity predictor by at least 1 point in each seed, with paired interval lower bound above zero. The reverse/nonpositive evidence is reported separately. Also compare both learned rankers with classical lexicographic first-candidate A.
- **T:** commit code/protocol/verifier before data. Generate fresh 8,192 ordered train and 512 dev DFAs from the frozen 56,014 grammar, seed 1172026, first offset where all six self-loop families occur in both prefixes of 2,048 and 8,192 and in dev. Each task has 24 deterministic membership observations. Fit the same table MLP at 2,048/320 and 8,192/80 for seeds 17/23/41, with fixed architecture, initialization, alpha and optimizer. At dev, for each candidate condition, filter the entire DFA grammar using observations and rank consistent candidates by summed binary cross-entropy on the 487 unobserved strings. A uses only lexicographic first consistent candidate. The same filter/candidate set is used for A, low and high. Save raw predictions, candidates, exact-equivalence labels, full-path timings and model artifacts. No test tasks are built.
- **D:** task-paired percentile bootstrap, 10,000 resamples and PCG64 seed 117202612, separately per seed. H1 support as above. H1 fails if all three per-seed difference upper bounds are ≤0; otherwise not meeting support is `UNCERTAIN`. H06 support requires high-minus-low exact-language point difference ≥+0.01 and lower bound >0 in all three seeds. H06 `FAIL_NO_POSITIVE_TRANSFER` requires all three upper bounds ≤0; otherwise `UNCERTAIN`. A and all routes are reported regardless of these labels. No pooled-seed claim.
- **C:** bit accuracy may not preserve DFA ranking; many distinct tables/structures can agree on observed strings; the finite string domain stops at length 8; candidate priors can affect ranking; compute equality is nominal and fit-time ratios are measured. Candidate filter and scorer may dominate serving cost.
- **U:** each seed shares identical dev tasks and the low/high training prefixes are nested within the 8,192 task sequence. Report paired task intervals per seed, actual fitted epochs, fit time, CPU/RSS, full-route latency and all candidate counts. Model seeds share task cases. No energy measurement unless available.

## Fixed systems

- Table MLP: widths 128/64, ReLU, Adam, alpha=1e-4, batch 128, learning rate 1e-3, early_stopping=False, tol=0, patience=max_iter+1, same initialization seed within each paired contrast.
- Low data: N=2,048, max_iter=320. High data: N=8,192, max_iter=80. Both yield 5,120 full minibatches and 655,360 task-target presentations.
- A: choose lowest catalog-index DFA consistent with 24 observations.
- C-low/C-high: same candidate set, rank on unobserved table positions by clipped binary cross-entropy under the corresponding table MLP.
- O: true DFA used only for metrics.

## Integrity and reproduction

Use R110 grammar source SHA-256 `418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c`. Independent verifier rebuilds grammar, split and labels, checks prediction/model hashes, reconstructs every candidate set and top-ranked DFA, verifies exact language equivalence and recomputes paired intervals. It imports no R117 runner and loads no models. CPU only, one BLAS/OpenMP thread, cap 1,800 process CPU-s and 1 GiB RSS; preserve partial artifacts if exceeded.

## Reproduction

```sh
python experiments/faustus_minimal/dfa_reconstruction/r117_dfa_data_diversity_transfer.py build-dev --out results/r117_dfa_data_diversity_transfer_20261226_attempt001/train_dev.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 R117_REGISTERED_COMMIT=<commit> python experiments/faustus_minimal/dfa_reconstruction/r117_dfa_data_diversity_transfer.py run-dev --data results/r117_dfa_data_diversity_transfer_20261226_attempt001/train_dev.json --out-dir results/r117_dfa_data_diversity_transfer_20261226_attempt001/run001
python scripts/verify_r117_dfa_data_diversity_transfer.py --data results/r117_dfa_data_diversity_transfer_20261226_attempt001/train_dev.json --results results/r117_dfa_data_diversity_transfer_20261226_attempt001/run001/dev_results.json --predictions results/r117_dfa_data_diversity_transfer_20261226_attempt001/run001/predictions.npz --out results/r117_dfa_data_diversity_transfer_20261226_attempt001/run001/independent_audit.json
```
