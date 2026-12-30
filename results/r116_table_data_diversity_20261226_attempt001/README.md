# R116 data diversity at matched update budget — attempt001

**Disposition: `SUPPORTS_DATA_DIVERSITY` in this synthetic DFA scope; independent audit `PASS_R116_DATA_AND_OUTPUT_AUDIT`.** At fixed 5,120 minibatch updates and 655,360 training-task presentations per fit, increasing distinct tasks from 2,048 to 8,192 improved development table accuracy by +5.73 to +6.93 percentage points across the three seeds. The measured CPU-time ratios were within 1% of parity. No test rows were generated.

## Preregistered design

Protocol and code were committed before data generation (`4224820`). A fresh train/dev sample was drawn from the frozen 56,014 four-state binary DFA grammar, seed 1162026, sample offset 0: 8,192 training tasks and 512 dev tasks. Training conditions are nested prefixes of the same random ordering. All six self-loop families occur in every prefix (2,048/4,096/8,192) and in development. Each task contains 24 deterministic membership observations.

The only varying axis is the count of distinct training tasks. To match the nominal update budget, the 2,048-task condition trains for 320 epochs, 4,096 for 160, and 8,192 for 80. Every condition therefore processes 655,360 task examples and 5,120 batches of 128. Hidden widths, optimizer, initialization seed and alpha=1e−4 are fixed. This estimates the value of distinct data under matched example presentations; it does not compare all practical training schedules.

## Results

|Seed|2,048 train / dev|4,096 train / dev|8,192 train / dev|8,192−2,048 dev (paired 95% CI)|CPU fit 2,048 → 8,192|
|---:|---:|---:|---:|---:|---:|
|17|93.58% / 65.77%|90.18% / 69.06%|86.63% / 72.70%|+6.935 pp [+6.151, +7.710]|16.287 → 16.474 s|
|23|93.52% / 65.77%|90.12% / 68.99%|86.63% / 72.38%|+6.612 pp [+5.819, +7.381]|16.511 → 16.843 s|
|41|93.57% / 66.40%|90.27% / 68.49%|86.72% / 72.13%|+5.730 pp [+4.957, +6.517]|16.768 → 16.639 s|

The 8,192−4,096 development differences are +3.39 to +3.65 pp, with all per-seed intervals above zero; 4,096−2,048 is +2.08 to +3.30 pp. Training accuracy declines as the same presentation budget is spread over more distinct tasks. This is the expected trade between repeated exposure and task diversity under this schedule. It supports H03 only for the generated task family and this model/training setup. It does not show that lack of data caused any historical architecture's underperformance.

## Costs and limits

All conditions ran the full registered epoch count. Fit time per seed is about 16.2–17.6 s per condition. Total process cost was 158.43 CPU-s / 158.51 s wall, peak RSS 389,580 KiB. Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, Intel Xeon Platinum 8573C; one BLAS/OpenMP thread. All final models have the same output architecture and are about 2.77 MB; the target table is 8,372,224 bytes and the precomputed grammar table is 28,623,154 bytes. The deployed inference model is unchanged across conditions; route costs are in `dev_results.json`. Energy was not measured.

This does not test real-world data, distribution shift outside the fixed grammar, H1/H2/H3, a generative model, or end-to-end language-to-structure acquisition. Conditions share nested training data and the same development tasks; per-seed task-bootstrap intervals are reported separately.

## Audit and reproduction

The independent verifier rebuilds the grammar, deterministic nested split, all observed labels and target tables; checks equal nominal presentations and updates, full requested epoch counts, model hashes and all saved predictions; then recomputes task metrics and paired intervals without loading models or importing the runner. Test rows remain absent.

```sh
python experiments/faustus_minimal/dfa_reconstruction/r116_table_data_diversity.py build-dev --out results/r116_table_data_diversity_20261226_attempt001/train_dev.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 R116_REGISTERED_COMMIT=4224820 python experiments/faustus_minimal/dfa_reconstruction/r116_table_data_diversity.py run-dev --data results/r116_table_data_diversity_20261226_attempt001/train_dev.json --out-dir results/r116_table_data_diversity_20261226_attempt001/run001
python scripts/verify_r116_table_data_diversity.py --data results/r116_table_data_diversity_20261226_attempt001/train_dev.json --results results/r116_table_data_diversity_20261226_attempt001/run001/dev_results.json --predictions results/r116_table_data_diversity_20261226_attempt001/run001/predictions.npz --out results/r116_table_data_diversity_20261226_attempt001/run001/independent_audit.json
sha256sum -c results/r116_table_data_diversity_20261226_attempt001/SHA256SUMS
```

All result data and checksums are retained. Use a fresh attempt directory for an exact replay; do not overwrite this attempt. Overall research objective remains active.
