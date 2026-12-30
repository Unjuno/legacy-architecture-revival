# R4b attempt r2: incomplete timing archive

Status: **INCOMPLETE / TIMING INVALID FOR COMPARISON.** The run produced validation predictions and accuracy summaries, but a code indentation defect placed the timing-result assignment outside the method loop. As a result, `summary.json` contains timing only for `MLP1024`; dictionary and keyed-linear timings were measured but discarded. No relative latency claim may use this attempt.

The 19,000 prediction rows and accuracy values are preserved exactly. This run used the already-viewed R4 validation split and is exploratory only. It did not read or create test data. Its outputs are not pooled with the corrected r3 timings. Reproduce the defect with the runner revision at commit `ac6dd2b`; use r3 for the complete three-method timing record.

The checksums in `SHA256SUMS` cover the preserved output files.
