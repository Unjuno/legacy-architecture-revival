# R40b post-hoc offline/serving amortization

Status: **POSTHOC_DESCRIPTIVE_ONLY**. This addendum performs arithmetic over archived R40 offline-cost records and R40b per-query timing samples. It does not change R40b's preregistered H2 PASS, refit models, reopen scoring, or introduce a new confirmation.

## Result

For one of the frozen student seeds, the amortized cost is estimated as

`teacher label extraction + student fitting + student worker overhead + N × student mean query latency`.

The comparator is

`teacher worker overhead + N × teacher mean query latency`.

Using the R40 recorded teacher-label extraction cost (68.353 s), seed-specific C fitting times (1.157–1.946 s), R40b worker wall times, and the 1,000 saved test-query timing samples gives a descriptive break-even of **1,213–1,229 queries** when the student pipeline must generate its own teacher labels. The measured test member contains 1,000 queries, so that test-sized one-off workload does not yet amortize the recorded label-extraction cost. If teacher labels already exist and only student fitting is incremental, the point estimate is **12–26 queries**.

Across the three seeds, C's arithmetic mean per-query latency is 24.31–25.19 ms; D's is 81.36 ms. Non-query worker overhead is estimated by subtracting the sum of saved per-query timings from each recorded worker wall time. The break-even calculation includes that difference in the numerator. Model fit and extraction costs are one-time; no recurring cost or parallel deployment scenario is modeled.

## Interpretation limits

These are post-hoc point estimates for one synthetic task, one 200-story/1,000-query test release, one CPU host, and one software/backend configuration. There is no confidence interval or independent workload confirmation for the amortization count. It does not include energy, currency, labor, maintenance, teacher/model acquisition, data preparation outside the recorded inference, or whether teacher outputs can be reused across deployments. The latency samples are read only from archived predictions; they are not used for model or threshold tuning. The R40b accuracy, speed, size, memory, and runtime-module findings remain exactly as archived.

## Reproduction

From the repository root:

```bash
python scripts/analyze_r40b_offline_amortization.py \
  --output results/r40b_offline_amortization_20261206_r1/amortization.json
```

The script uses only `results/r40_babi_task03_h1_h2_h3_20261205_r1/profile.json`, `results/r40b_h2_test_confirmation_20261206_r1/profile.json`, and the four archived R40b route prediction files. Their SHA-256 values and this output are listed in `SHA256SUMS`.
