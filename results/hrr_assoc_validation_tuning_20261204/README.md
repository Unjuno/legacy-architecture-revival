# HRR MLP validation-only adequacy tuning

Status: **VALIDATION_ONLY_TUNING**; not confirmatory. This follow-up reuses only the initial R4 run's archived 12,000 training and 6,000 validation episodes. The runner has no test input and refuses to run if a test file exists in the source archive. No test episodes were generated or read.

The fixed primary condition is 16 facts per episode and the 95% comparator adequacy gate is unchanged. One development seed (11) and up to 120 Adam iterations were used for hidden widths 512 and 1,024. Both reached the iteration cap and emitted a non-convergence warning.

| Hidden width | Validation accuracy, all fact counts | Validation accuracy, 16 facts | Fit seconds | Parameter bytes |
|---:|---:|---:|---:|---:|
| 512 | 75.95% | 61.10% | 65.45 | 2,263,104 |
| 1,024 | 81.04% | 72.45% | 144.29 | 4,526,144 |

The larger candidate improved over the initial 256-unit MLP's 46.83% at 16 facts, but remains 22.55 percentage points below the adequacy gate. Therefore H3 is **NOT_RUN** and no test split should be opened under this protocol. This is evidence about the comparator/encoding adequacy, not HRR quality, historical failure causes, H1 or H2.

Reproduce from repository root with system Python and the recorded dependencies:

```bash
python scripts/tune_hrr_mlp_validation.py \
  --input results/hrr_assoc_memory_20261204/working \
  --out results/hrr_assoc_validation_tuning_20261204
```

The archive preserves both fitted MLPs, exact train/validation input hashes, candidate metrics, warnings, environment details and `SHA256SUMS`. Run `sha256sum -c SHA256SUMS` from this directory to check integrity.
