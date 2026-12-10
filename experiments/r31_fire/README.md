# R31 FIRE train-only preflight

Status: **PREREGISTERED_NOT_RUN**. No FIRE split payload was downloaded or parsed when this protocol and code were written. Do not access dev/test during the preflight.

Data source: author repository `hmhamad/FIRE`, pinned commit `5369a3bc47f99e836c1bf2a71e7ebd3bf3de1be7`, CC BY 4.0. File sizes and Git blobs are in `source_manifest.json`. Fetch only `fire/data/fire_train.json` from the exact commit. Verify Git blob and byte count; compute and commit SHA-256 in the manifest before parsing any JSON. Do not put sentence contents in the repository.

The preflight uses Python standard library only. After the finalized manifest is committed, run:

```bash
python experiments/r31_fire/train_preflight.py \
  --data /tmp/fire_train.json \
  --out results/fire_train_preflight_20261205_r1/train_profile.json
python scripts/verify_r31_fire_train_preflight.py \
  --data /tmp/fire_train.json \
  --archive results/fire_train_preflight_20261205_r1/train_profile.json \
  --out results/fire_train_preflight_20261205_r1/independent_audit.json
```

The runner and verifier emit aggregate counts/hashes only. The README example fingerprint is checked without saving text; any match must be excluded from any future model run. Keep all R31 model experiments separately preregistered after this data-mechanics gate. See [`R31 preflight plan`](../../research/R31_FIRE_TRAIN_PREFLIGHT_PLAN.md) and [`candidate audit`](../../research/R31_FIRE_H2_CANDIDATE_AUDIT.md).
