# R17 SHRUTI broad-pulse mechanics

Frozen input: `r17_broad_pulse_manifest_v1.json`. Result status is recorded in the dated `results/shruti_r17_broad_pulse_*/` archive.

From the repository root, run:

```bash
python experiments/shruti_cm5/r17_broad_pulse_runner.py \
  --manifest experiments/shruti_cm5/r17_broad_pulse_manifest_v1.json \
  --output /tmp/r17_observed.jsonl
python scripts/verify_shruti_r17.py \
  --manifest experiments/shruti_cm5/r17_broad_pulse_manifest_v1.json \
  --observed /tmp/r17_observed.jsonl \
  --report /tmp/r17_audit.json
```

This finite mechanics check uses only Python's standard library. It is not a timing benchmark or an H1/H2/H3 study.
