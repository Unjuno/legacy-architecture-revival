# R59 FLDx2 train-only structure preflight

This registered preflight profiles only the official FLDx2 train shard. It produces aggregate counts and hashes, never row text, formulas, IDs, or predictions. Validation and test files are not part of the command.

## Source and dependency

- Dataset revision: `hitachi-nlp/FLDx2` at `4ed4bc0dac57ebe4b34020070f29f8105d672e57`.
- Train shard SHA-256: `fd6c71ab50e05c0cc633cb8d7df3b03b9697d3e5afd0651b5460332e7fd2d429`.
- Install the single pinned dependency with `python -m pip install -r experiments/r59_fldx2/requirements.lock`.
- The pinned parquet shard is 146,752,870 bytes and stays outside Git.

## Run

```bash
curl -fL 'https://huggingface.co/datasets/hitachi-nlp/FLDx2/resolve/4ed4bc0dac57ebe4b34020070f29f8105d672e57/data/train-00000-of-00001.parquet' -o /tmp/fldx2_train.parquet
sha256sum /tmp/fldx2_train.parquet
python scripts/profile_fldx2_train.py --input /tmp/fldx2_train.parquet --output results/fldx2_train_preflight_20261205_r1/profile.json
python scripts/verify_fldx2_train_profile.py --input /tmp/fldx2_train.parquet --profile results/fldx2_train_preflight_20261205_r1/profile.json --output results/fldx2_train_preflight_20261205_r1/verification.json
```

Do not request validation or test as part of R59. The independent verifier rereads the same train-only shard and recomputes aggregates without importing the profiler. Full protocol and decision thresholds: [R59 plan](../../research/R59_FLDX2_TRAIN_PREFLIGHT_PLAN.md); source/rights audit: [R58](../../research/R58_FLDX2_CANDIDATE_AUDIT.md).

## R60 follow-up

R60 uses the same pinned train-only shard for a separately preregistered safe-Horn scope feasibility audit. See [R60 plan](../../research/R60_FLDX2_HORN_SCOPE_PLAN.md). It has its own profiler and independently implemented Pratt-parser verifier; it does not alter R59's failed threshold or access validation/test.
