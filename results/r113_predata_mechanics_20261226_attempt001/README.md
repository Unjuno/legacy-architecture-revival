# R113 pre-data mechanics preflight — attempt001

**Status: `PASS_DATA_FREE_PREFLIGHT_WITH_HARNESS_CORRECTION`.** Commit `aab2122` contains the frozen R113 protocol, builder/scorer and independent verifier. No R113 task rows, membership labels, model fit or test data were created.

## Checks

- Python byte-compilation and both CLI help paths passed.
- The frozen R110 grammar enumerated 56,014 structures. The registered split sampler selected offset 0 and produced disjoint indices of 4,096/512/512, with every self-loop family 0–5 present in all three splits.
- A toy table fixture verified that the registered binary-cross-entropy candidate rank selects the lower-loss candidate.
- A false-gate builder probe raised the expected refusal and wrote no test file.
- The R110 scorer source matched its frozen SHA-256.

The first data-free split smoke command itself failed because its assertion used Python list `&` instead of converting the lists to sets; it stopped before the candidate-ranking assertions and wrote no files. The assertion was corrected to set intersections and the same check then passed. This was a smoke-command typo, not an experiment implementation or data failure; it is preserved here rather than omitted.

## Environment and source hashes

Python 3.12.14; NumPy 2.3.5; scikit-learn 1.8.0; SciPy 1.17.0; joblib 1.5.3; threadpoolctl 3.6.0.

- R113 builder: `5f48f7c1107a6a6ab5f7c09f5c6ec26fe2983b2c021036e2271ea7d91bdfb1cf`
- R113 independent verifier: `186e35555a67bac681f511c38ba57a282d4eaef8ddc5dab530494e9a39555dab`
- R113 protocol: `2c85c05c1e831d7204c932cbf35708cbf08765ce483912d58f9888e752b9fedd`
- Frozen R110 runner: `418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c`

## Reproduction

```sh
python -m py_compile \
  experiments/faustus_minimal/dfa_reconstruction/r113_function_table_prior.py \
  scripts/verify_r113_function_table_prior.py
python experiments/faustus_minimal/dfa_reconstruction/r113_function_table_prior.py --help
python scripts/verify_r113_function_table_prior.py --help
```

The next action is registered R113 train/development data generation only. Test creation remains blocked until the independent output audit passes and the explicit dev gate authorizes it.
