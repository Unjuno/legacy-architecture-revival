# HRR capacity resource audit

Status: **RESOURCE_AUDIT_REPLICATION**. This follow-up was registered after the initial capacity curve had been inspected, solely because the first run omitted process peak RSS. It does not alter the capacity study's data, thresholds, or accuracy interpretation.

Peak process RSS was **168,348 KiB** on AMD EPYC 9V74, Linux x86_64, Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0 with one thread. This is a whole-run maximum that includes retained synthetic episodes and prediction records, not an isolated HRR working set.

The deterministic episode and prediction SHA-256 values exactly match the original [capacity archive](../hrr_capacity_20261204/README.md):

- Episodes: `56279142a3857066a5bbb4b415ac97dcafc6b61b1785f1ace213e506a3ee1642`
- Predictions: `c0a36334a20f7500f428ed3b67cfdfc0d99aa0513c530b02c054b7ae72ca1a7d`

Reproduce from the repository root with the committed resource-audit runner:

```bash
python experiments/hrr_memory/hrr_capacity.py \
  --run results/hrr_capacity_resource_audit_20261204 \
  58809ec94507f049ecd018bfb324be37a558b510
```

This separate archive includes all outputs and `SHA256SUMS`; run `sha256sum -c SHA256SUMS` from this directory. The initial capacity archive remains preserved.
