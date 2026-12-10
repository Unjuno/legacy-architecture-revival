# R101 pilot 002 execution guide

This is a reproduction sequence, not authorization to cross a protocol gate. Do not generate registered rows until the exact frozen commit has passed an independent source review and a matching attestation exists. Keep the attestation and all generated artifacts; use a new, empty attempt directory and never overwrite prior attempts.

From the repository root, after review is complete and the review attestation JSON records that exact reviewed commit:

```bash
export PYTHONPATH=.
DATA_ROOT=results/r101_teacher_depth_pilot_20261207_attempt015

# Freeze only a committed, clean source tree. The manifest is written outside Git.
python scripts/freeze_r101_teacher_pilot002.py \
  --out /tmp/r101_teacher_depth_pilot002_freeze.json

# The attestation's reviewed_commit must equal the commit in that freeze.
python experiments/r101_teacher_pilot002/generate_inputs.py \
  --out "$DATA_ROOT/data" \
  --freeze /tmp/r101_teacher_depth_pilot002_freeze.json \
  --review-attestation /tmp/r101_teacher_pilot002_review.json

# Input-only audit must pass before target generation.
python scripts/audit_r101_teacher_pilot002_data.py "$DATA_ROOT/data" \
  --stage inputs --out "$DATA_ROOT/data/input_audit.json"

# Labels are generated only after the input audit passes.
python experiments/r101_teacher_pilot002/label_inputs.py "$DATA_ROOT/data" \
  --input-audit "$DATA_ROOT/data/input_audit.json"
python scripts/audit_r101_teacher_pilot002_data.py "$DATA_ROOT/data" \
  --stage labels --preaudit "$DATA_ROOT/data/input_audit.json" \
  --out "$DATA_ROOT/data/label_audit.json"

# Fit and development scoring require the independent label audit.
python experiments/r101_teacher_pilot002/train.py \
  --data "$DATA_ROOT/data" --audit "$DATA_ROOT/data/label_audit.json" \
  --out "$DATA_ROOT/models"
python experiments/r101_teacher_pilot002/score.py \
  --data "$DATA_ROOT/data" --models "$DATA_ROOT/models" \
  --audit "$DATA_ROOT/data/label_audit.json" --out "$DATA_ROOT/score"
python scripts/replay_r101_teacher_pilot002.py \
  --data "$DATA_ROOT/data" --models "$DATA_ROOT/models" \
  --score "$DATA_ROOT/score" --out "$DATA_ROOT/replay"
```

The input audit and label generation must run on the exact reviewed clean HEAD. Later audit, training, scoring, replay, and archival commits may advance HEAD; these downstream stages verify the archived attestation/freeze hashes and every frozen source-file hash. Never modify a frozen source file for a rerun: create a new source review, freeze, and attempt instead.

The 14,400-second cap covers all nine fits and their development evaluation. If any command fails, preserve the partial directory and logs, assign the next attempt number, and do not repair or reuse generated rows for a changed source. Confirmation is prohibited by pilot 002 even if the development screen passes; only a new preregistration may authorize it.
