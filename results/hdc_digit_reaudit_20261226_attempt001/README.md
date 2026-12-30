# HDC digit artifact re-audit — attempt001

Date: 2026-12-26. Status: **PASS_SAVED_ARTIFACT_RECHECK; FRESH_MODEL_RERUN_NOT_RUN**.

## What was checked

From the repository root, `python scripts/verify_hdc.py results/hdc_digits_pilot` exited 0: 21 method/seed rows, three seeds, 450 fixed test examples and 9,450 clean predictions passed. The exact reproduction verifier exited 0 and confirmed that the saved run_02 rows and predictions match the historical pilot exactly. The pilot manifest passed from the repository root, and the run_02 manifest passed from its own directory.

This is a fresh execution of deterministic verification code over existing artifacts, not a fresh model fit. `verify_hdc_reproduction.py` loads and compares the archived `run_02` output; it does not invoke `hdc_revival.py`. The stored run_02 measurement says 42.616 seconds and child peak RSS 430,324 KiB. These values are historical run metadata, not measured in this audit.

Current Python is 3.12.14, can import NumPy/scikit-learn/SciPy but not PyTorch; the run launcher’s `/tmp/lar-torch` dependency is absent. Therefore a new full model rerun was not possible without installing/downloading the pinned CPU PyTorch dependency. No install or network fetch was attempted.

## Reproduced narrow result

The fixed-split accuracy aggregates remain: A raw HDC 85.26%, B teacher+HDC 96.44%, C distilled MLP+HDC 96.07%, D attention teacher 96.67%, E plain MLP+HDC 92.96%, F plain MLP 96.37%, G distilled MLP 97.78%. The saved run_02 latency medians are 11.58, 275.12, 16.31, 222.80, 16.29, 7.44 and 7.19 microseconds respectively. Pilot-verifier latency reads 12.03, 309.90, 18.54, 273.49, 17.26, 7.99 and 7.80 microseconds from the historical pilot. Neither is a timing measurement from this audit. The result favors the small MLPs on this task; B’s 0.07 percentage-point descriptive advantage over F has no new split or inferential support. No H2 noninferiority or H3 advantage is established.

## Reproduction commands

```sh
python scripts/verify_hdc.py results/hdc_digits_pilot
python scripts/verify_hdc_reproduction.py --historical results/hdc_digits_pilot --run results/hdc_digits_reproduction_20261204/run_02
sha256sum -c results/hdc_digits_pilot/SHA256SUMS
(cd results/hdc_digits_reproduction_20261204/run_02 && sha256sum -c SHA256SUMS)
```

Raw verifier outputs and environment/boundary record are in this directory. Existing pilot/reproduction artifacts were not overwritten.
