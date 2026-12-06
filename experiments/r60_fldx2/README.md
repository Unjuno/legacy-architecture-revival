# R60 FLDx2 safe-Horn scope audit

This registered train-only feasibility audit uses the R59-pinned FLDx2 train shard. It counts a bounded, explicitly defined safe universal-Horn fragment; it is not a benchmark and does not access validation or test.

## Environment and run

Install `pyarrow==18.1.0` from `experiments/r59_fldx2/requirements.lock`. The shard checksum and revision are pinned in [the protocol](../../research/R60_FLDX2_HORN_SCOPE_PLAN.md).

```bash
python scripts/profile_fldx2_horn_scope.py --input /tmp/fldx2_train.parquet --output results/fldx2_horn_scope_20261205_r1/attempt_001/profile.json
python scripts/verify_fldx2_horn_scope.py --input /tmp/fldx2_train.parquet --profile results/fldx2_horn_scope_20261205_r1/attempt_001/profile.json --output results/fldx2_horn_scope_20261205_r1/attempt_001/verification.json
```

The verifier independently parses formulas using a Pratt parser and recomputes counts and tree fingerprints. Outputs are aggregate-only; the public source shard remains outside Git.
